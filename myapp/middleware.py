from django.urls import reverse
from django.shortcuts import redirect

class RedirectAuthenticatedUserMiddleware: # Runs only one time when Django starts
    def __init__(self , get_response):
        self.get_response = get_response
        
    def __call__(self, request): # Runs for every incoming request
         # CHECK WHETHER THE USER IS ALREADY LOGIN OR NOT
        if request.user.is_authenticated:
            # LIST OF PATHS TO CHECK
            paths_to_redirect = [reverse('blog:login'), reverse('blog:register')] # List of pages that logged-in user should not visit
            
            if request.path in paths_to_redirect:
                return redirect(reverse('blog:index')) # REDIRECT TO HOMEPAGE
            
        response = self.get_response(request)  
        return response
        
class RestrictedUnauthenticatedUserMiddleware:
    def __init__(self , get_response):
        self.get_response = get_response   
        
    def __call__(self, request):
        restricted_path = [reverse('blog:dashboard')]    

        if not request.user.is_authenticated and request.path in restricted_path: # THE USER IS NOT LOGIN BUT THE USER IS IN RESTRICTED PATH THEN REDIRECT TO LOGIN 
            return redirect(reverse('blog:login'))
        
        response = self.get_response(request)  
        return response
        
        
