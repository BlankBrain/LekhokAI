import sys; sys.path.append('.'); from auth_models import AuthService; result = AuthService.authenticate_user('admin@karigorai.com', 'AdminPassword123!'); print('Auth result:', result)
