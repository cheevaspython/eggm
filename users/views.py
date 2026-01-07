from rest_framework import viewsets, permissions, response, views, status

from users.models import CustomUser
from users.serializers import (
    CustomUserSerializer,
    CheckMasterPasswordSerializer,
    UpdateTextStyleSerializer,
)
from users.services import master_pass_validate


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer


class WhoamiApiView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        response_dict = {
            "user_id": request.user.id,
            "user_role": request.user.role,
            "user_first_name": request.user.first_name,
            "user_last_name": request.user.last_name,
            "user_permission": request.user.permission_status,
            "user_text_style": request.user.text_style,
        }
        return response.Response(response_dict)

    def post(self, request):
        serializer = CheckMasterPasswordSerializer(data=request.data)
        serializer.is_valid()
        if master_pass_validate(serializer.data, request.user):
            return response.Response({"entered_password": True})
        return response.Response({"entered_password": False})

    def patch(self, request):
        serializer = UpdateTextStyleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.text_style = serializer.validated_data["text_style"]
        request.user.save(update_fields=["text_style"])
        return response.Response(
            {"message": "Text style updated successfully."}, status=status.HTTP_200_OK
        )
