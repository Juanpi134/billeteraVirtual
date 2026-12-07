from django.shortcuts import render,redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import RegistroForm, LoginForm

# Create your views here.
#se define una vista de registro que hereda de CreateView y utiliza el formulario de registro personalizado.
class CustomLoginView(LoginView): 
    template_name = 'authentication/login.html' 
    authentication_form = LoginForm 
    redirect_authenticated_user = True

class CustomLogoutView(LogoutView): 
    next_page = reverse_lazy('authentication:login')

    def registro_view(request):
        if request.user.is_authenticated: 
            return redirect('ledger:dashboard')

        if request.method == 'POST':
            form = RegistroForm(request.POST) 
            if form.is_valid():
                 user = form.save() 
                 login(request, user)
                 messages.success(request, f"¡Bienvenido a TuBilletera, {user.username}!") 
                 return redirect('ledger:dashboard')
        else: 
            form = RegistroForm()
            return render(request, 'authentication/register.html', {'form': form})