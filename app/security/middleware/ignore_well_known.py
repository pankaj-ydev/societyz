from django.http import HttpResponseNotFound

class IgnoreWellKnownMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # agar URL .well-known se start hota hai, ignore kar do silently
        if request.path.startswith("/.well-known/appspecific/"):
            # return empty 404 bina terminal log ke
            return HttpResponseNotFound("")
        return self.get_response(request)
