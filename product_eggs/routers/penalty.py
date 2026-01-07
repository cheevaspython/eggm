from rest_framework import routers

from product_eggs.views.penalty import PenaltyModelViewSet

penalty_router = routers.SimpleRouter()
penalty_router.register(r"", PenaltyModelViewSet)
