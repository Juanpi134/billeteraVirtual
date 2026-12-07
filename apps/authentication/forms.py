from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm 
from .models import CustomUser

#se define un formulario de registro personalizado que hereda de UserCreationForm y agrega un campo adicional para seleccionar el tipo de cuenta.
class RegistroForm(UserCreationForm):
     tipo = forms.ChoiceField(
           choices=CustomUser.Tipo.choices, 
           widget=forms.Select(attrs={'class': 'form-select'}),
            label="Tipo de Cuenta" )

#se define un formulario de inicio de sesión personalizado que hereda de AuthenticationForm y agrega un campo adicional para seleccionar el tipo de cuenta.
class Meta: 
        model = CustomUser
        fields = ('email', 'username', 'documento', 'tipo')
        widgets = { 'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'tu@email.com'}), 
                   'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'}), 
                   'documento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'DNI / CUIT'}), }

        #se define un método init para personalizar los widgets de los campos de contraseña en el formulario de registro y el formulario de inicio de sesión.
        def __init__(self, *args, **kwargs):
             super().__init__(*args, **kwargs) 
             for field in ['password', 'password2']: 
                  if field in self.fields: self.fields[field].widget.attrs.update({'class': 'form-control'})

        #se define un formulario de inicio de sesión personalizado que hereda de AuthenticationForm y agrega un campo adicional para seleccionar el tipo de cuenta.
        class LoginForm(AuthenticationForm): 
            username = forms.EmailField( label="Email",
                                         widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'tu@email.com', 'autofocus': True}) ) 
            password = forms.CharField( label="Contraseña", widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}) )