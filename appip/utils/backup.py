import os
import json
import zipfile
from datetime import datetime
from django.conf import settings
from django.core import serializers
import shutil

class BackupManager:
    @staticmethod
    def create_backup():
        """Создание резервной копии базы данных и медиафайлов"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        backup_filename = f"backup_{timestamp}.zip"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        try:
            with zipfile.ZipFile(backup_path, 'w') as backup_zip:
                # 1. Резервное копирование базы данных
                db_backup_data = {}
                
                # Получаем все модели
                from django.apps import apps
                for model in apps.get_models():
                    if model._meta.app_label == 'appip':  # Только модели нашего приложения
                        model_name = model._meta.model_name
                        data = serializers.serialize('json', model.objects.all())
                        db_backup_data[model_name] = data
                
                # Сохраняем данные БД в JSON
                db_backup_json = json.dumps(db_backup_data, ensure_ascii=False, indent=2)
                backup_zip.writestr('database.json', db_backup_json)
                
                # 2. Резервное копирование медиафайлов
                media_dir = settings.MEDIA_ROOT
                if os.path.exists(media_dir):
                    for root, dirs, files in os.walk(media_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, settings.BASE_DIR)
                            backup_zip.write(file_path, arcname)
                
                # 3. Добавляем метаданные
                metadata = {
                    'created_at': timestamp,
                    'database': 'PostgreSQL',
                    'version': '1.0',
                    'models_backed_up': list(db_backup_data.keys())
                }
                backup_zip.writestr('metadata.json', json.dumps(metadata, indent=2))
            
            return {
                'success': True,
                'filename': backup_filename,
                'path': backup_path,
                'size': os.path.getsize(backup_path),
                'timestamp': timestamp
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def safe_restore_backup(backup_path, restore_mode='missing'):
        """Безопасное восстановление данных из резервной копии"""
        try:
            temp_dir = os.path.join(settings.BASE_DIR, 'temp_restore')
            os.makedirs(temp_dir, exist_ok=True)
            
            with zipfile.ZipFile(backup_path, 'r') as backup_zip:
                # Извлекаем файлы
                backup_zip.extractall(temp_dir)
                
                # 1. Восстанавливаем базу данных
                db_file_path = os.path.join(temp_dir, 'database.json')
                if not os.path.exists(db_file_path):
                    return {'success': False, 'error': 'Файл базы данных не найден в резервной копии'}
                
                with open(db_file_path, 'r', encoding='utf-8') as f:
                    db_data = json.load(f)
                
                # Восстанавливаем данные в зависимости от режима
                from django.apps import apps
                restored_count = 0
                warnings = []
                
                for model_name, serialized_data in db_data.items():
                    try:
                        model = apps.get_model('appip', model_name)
                        model_display_name = model._meta.verbose_name or model_name
                        
                        for obj in serializers.deserialize('json', serialized_data):
                            try:
                                if restore_mode == 'missing':
                                    # Режим 1: Только отсутствующие данные
                                    if not BackupManager._object_exists(model, obj.object):
                                        obj.save()
                                        restored_count += 1
                                        
                                elif restore_mode == 'full':
                                    # Режим 2: Полное восстановление (с заменой)
                                    # Сначала удаляем существующий объект, если есть
                                    existing_obj = BackupManager._get_existing_object(model, obj.object)
                                    if existing_obj:
                                        existing_obj.delete()
                                    obj.save()
                                    restored_count += 1
                                    
                                elif restore_mode == 'skip_existing':
                                    # Режим 3: Пропускать существующие
                                    if not BackupManager._object_exists(model, obj.object):
                                        obj.save()
                                        restored_count += 1
                                    else:
                                        warnings.append(f"Пропущена существующая запись: {model_display_name}")
                                
                            except Exception as e:
                                warnings.append(f"Ошибка при восстановлении {model_display_name}: {str(e)}")
                                
                    except Exception as e:
                        warnings.append(f"Ошибка модели {model_name}: {str(e)}")
                
                # 2. Восстанавливаем медиафайлы (только отсутствующие)
                media_files_restored = 0
                for item in backup_zip.namelist():
                    if item.startswith('media/') and not item.endswith('/'):
                        source_path = os.path.join(temp_dir, item)
                        target_path = os.path.join(settings.BASE_DIR, item)
                        
                        # Создаем папку, если её нет
                        os.makedirs(os.path.dirname(target_path), exist_ok=True)
                        
                        # Копируем только если файл не существует
                        if os.path.exists(source_path) and not os.path.exists(target_path):
                            with open(source_path, 'rb') as source, open(target_path, 'wb') as target:
                                target.write(source.read())
                            media_files_restored += 1
                
                # Очищаем временную папку
                shutil.rmtree(temp_dir)
                
                message = f'Восстановление завершено. Добавлено {restored_count} записей.'
                if media_files_restored > 0:
                    message += f' Восстановлено {media_files_restored} медиафайлов.'
                
                return {
                    'success': True,
                    'message': message,
                    'restored_count': restored_count,
                    'media_files_restored': media_files_restored,
                    'warnings': warnings
                }
                
        except Exception as e:
            # Убедимся, что временная папка удалена даже при ошибке
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def _object_exists(model, obj):
        """Проверяет, существует ли объект в базе данных"""
        try:
            if hasattr(obj, 'id') and obj.id:
                return model.objects.filter(pk=obj.pk).exists()
            elif hasattr(obj, 'login'):  # Для пользователей
                return model.objects.filter(login=obj.login).exists()
            elif hasattr(obj, 'title') and hasattr(obj, 'developer'):  # Для игр
                return model.objects.filter(title=obj.title, developer=obj.developer).exists()
            else:
                # Если нет уникального идентификатора, считаем что не существует
                return False
        except:
            return False

    @staticmethod
    def _get_existing_object(model, obj):
        """Находит существующий объект в базе данных"""
        try:
            if hasattr(obj, 'id') and obj.id:
                return model.objects.filter(pk=obj.pk).first()
            elif hasattr(obj, 'login'):  # Для пользователей
                return model.objects.filter(login=obj.login).first()
            elif hasattr(obj, 'title') and hasattr(obj, 'developer'):  # Для игр
                return model.objects.filter(title=obj.title, developer=obj.developer).first()
        except:
            return None
    
    @staticmethod
    def list_backups():
        """Получение списка резервных копий"""
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        if not os.path.exists(backup_dir):
            return []
        
        backups = []
        for filename in os.listdir(backup_dir):
            if filename.endswith('.zip') and filename.startswith('backup_'):
                file_path = os.path.join(backup_dir, filename)
                stats = os.stat(file_path)
                backups.append({
                    'filename': filename,
                    'path': file_path,
                    'size': stats.st_size,
                    'created_at': datetime.fromtimestamp(stats.st_mtime),
                    'size_mb': round(stats.st_size / (1024 * 1024), 2)
                })
        
        # Сортируем по дате создания (новые сначала)
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        return backups
    
    @staticmethod
    def delete_backup(filename):
        """Удаление резервной копии"""
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        file_path = os.path.join(backup_dir, filename)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False