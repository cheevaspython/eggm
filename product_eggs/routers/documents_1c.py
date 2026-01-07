from rest_framework import routers

from product_eggs.views.documents_1c_view import OneCDocumentsViewSet

oneC_eggs_router = routers.SimpleRouter()
oneC_eggs_router.register(r'', OneCDocumentsViewSet)
