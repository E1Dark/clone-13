class ViewCountMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Увеличиваем счетчик просмотров для детальной страницы объявления
        if request.path.startswith('/listings/') and request.method == 'GET':
            path_parts = request.path.split('/')
            if len(path_parts) == 3 and path_parts[2]:  # /listings/uuid/
                from .models import Listing
                try:
                    listing = Listing.objects.get(id=path_parts[2])
                    listing.views_count += 1
                    listing.save()
                except Listing.DoesNotExist:
                    pass
        
        return response