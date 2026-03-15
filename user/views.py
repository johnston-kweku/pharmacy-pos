from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST
from .models import User
from .forms import UserCreationForm, RoleLoginForm
from user.decorators import role_required

@login_required
@role_required('MANAGER')
def create_user(request):

    if request.method == 'POST':
        form = UserCreationForm(request.POST, creator=request.user)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.created_by = request.user

            if not request.user.can_create_role(user.role):
                return HttpResponseForbidden("You do not have permission to create this type of user.")
            
            user.save()
            return redirect('crack:manager')
        
    else:
        form = UserCreationForm(creator=request.user)

    return render(request, 'user/create_user.html', {'form': form})


class RoleLoginView(LoginView):
    form_class = RoleLoginForm
    template_name = 'user/login.html'

    def form_valid(self, form):
        user = form.get_user()
        selected_role = form.cleaned_data.get('role')

        if user.role != selected_role:
            return render(self.request, 'crack/forbidden.html')
        
        
        login(self.request, user)
        if user.is_manager() or user.is_superuser:
            return redirect('crack:manager')
        elif user.is_wholesaler():
            return redirect('crack:wholesaler')
        elif user.is_retailer():
            return redirect('crack:retailer')
        

def logout_view(request):
    logout(request)
    return redirect('user:login')

def manage_users(request):
    if not request.user.is_manager() and not request.user.is_superuser:
        return render(request, 'crack/forbidden.html')
    
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'user/manage_users.html', {
        'users':users
    })

@require_POST
def toggle_user_active(request, user_id):
    # fetch the target user
    target = get_object_or_404(User, id=user_id)

    # block if target is superuser and current user is not superuser
    if target.is_superuser and not request.user.is_superuser:
        return JsonResponse({"success": False, "error": "Cannot change superuser status"}, status=403)

    # only managers or superusers can toggle other users
    if not (request.user.is_manager() or request.user.is_superuser):
        return JsonResponse({"success": False, "error": "Permission denied"}, status=403)

    # toggle
    target.is_active = not target.is_active
    target.save()

    return JsonResponse({"success": True, "new_status": target.is_active})


def delete_user(request, user_id):
    if not request.user.is_superuser:
        return JsonResponse({'success':False}, status=403)
    
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return JsonResponse({'success':True})
        






