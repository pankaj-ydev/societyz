import traceback
from django.shortcuts import render
from server.models import ErrorLog

class ErrorLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Handle 404 if response status code is 404
        if response.status_code == 404:
            return render(request, 'errors/404.html', status=404)
            
        return response

    def process_exception(self, request, exception):
        # Skip 404s (handled above or by Django)
        # But wait, if view raises Http404, it might come here? 
        # Usually Http404 is caught by Django's BaseHandler and converted to 404 response.
        
        # Log to DB for non-404 errors
        error_message = str(exception)
        tb_str = traceback.format_exc()
        
        # Create ErrorLog entry
        if request.user.is_authenticated:
            user = request.user
        else:
            user = None
            
        ErrorLog.objects.create(
            user=user,
            url=request.build_absolute_uri(),
            error_message=error_message,
            traceback=tb_str
        )
        
        # Return custom 500 page
        return render(request, 'errors/500.html', status=500)
