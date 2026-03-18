from .utils import GatewayUser, AnonymousGatewayUser


def gateway_user(request):
    """
    Injects a ``user`` variable into every template context so the existing
    templates work without modification (they check user.is_authenticated,
    user.customer_profile, user.employee_profile, etc.).
    """
    session_data = request.session.get('gateway_user')
    if session_data:
        user = GatewayUser(session_data)
    else:
        user = AnonymousGatewayUser()
    return {'user': user}
