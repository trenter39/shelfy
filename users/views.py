from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic.edit import CreateView

from .forms import CustomUserCreationForm, ProfileUpdateForm, UserUpdateForm
from .models import Profile


def _build_profile_context(user, profile, user_form, profile_form, editing=False):
    full_name = f'{user.first_name} {user.last_name}'.strip()
    return {
        'profile': profile,
        'full_name': full_name,
        'has_personal_info': bool(profile.phone or profile.city),
        'user_form': user_form,
        'profile_form': profile_form,
        'editing': editing,
    }


class RegisterView(CreateView):
    template_name = 'auth/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')


class ProfileView(LoginRequiredMixin, View):
    template_name = 'profile.html'

    def get(self, request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

        context = _build_profile_context(
            request.user,
            profile,
            user_form,
            profile_form,
            editing=False,
        )
        return render(request, self.template_name, context)


class ProfileEditView(LoginRequiredMixin, View):
    template_name = 'profile.html'

    def get(self, request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

        context = _build_profile_context(
            request.user,
            profile,
            user_form,
            profile_form,
            editing=True,
        )
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)

        is_user_valid = user_form.is_valid()
        is_profile_valid = profile_form.is_valid()

        if is_user_valid and is_profile_valid:
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been successfully updated!')
            return redirect('profile')

        # Keep the hero card showing saved values while the form retains submitted data and errors.
        request.user.refresh_from_db()
        profile.refresh_from_db()

        context = _build_profile_context(
            request.user,
            profile,
            user_form,
            profile_form,
            editing=True,
        )
        return render(request, self.template_name, context)