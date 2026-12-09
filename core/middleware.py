from django.contrib.auth import SESSION_KEY


class SiteSessionMiddleware:
    """Honor the last-tab close hint after a short navigation grace period."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        closed = request.COOKIES.get('moviespace_closed')
        if closed and 'moviespace_navigating' not in request.COOKIES and SESSION_KEY in request.session:
            request.session.flush()
        return self.get_response(request)
