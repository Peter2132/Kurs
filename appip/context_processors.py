def user_context(request):
    return {
        'user': {
            'id': request.session.get('user_id'),
            'login': request.session.get('user_login'),
            'name': request.session.get('user_name'),
            'role': request.session.get('user_role'),
            'is_authenticated': 'user_id' in request.session
        }
    }