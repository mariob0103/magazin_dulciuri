from django import forms
#lab6
from django.contrib.auth.forms import UserCreationForm
from .models import Utilizator, Profil
from django.contrib.auth.forms import AuthenticationForm

class ContactForm(forms.Form):
    nume = forms.CharField(max_length=100, label='Nume', required=True)
    email = forms.EmailField(label='Email', required=True)
    mesaj = forms.CharField(widget=forms.Textarea, label='Mesaj', required=True)

class FormularInregistrare(UserCreationForm):
    first_name = forms.CharField(max_length=150, label="Prenume")
    last_name = forms.CharField(max_length=150, label="Nume")
    email = forms.EmailField(required=True)
    telefon = forms.CharField(max_length=15)

    tara = forms.CharField(max_length=50, required=False, label="Țară")
    judet = forms.CharField(max_length=50, required=False, label="Județ")
    oras = forms.CharField(max_length=50, required=False, label="Oraș")
    strada = forms.CharField(max_length=150, required=False)

    class Meta:
        model = Utilizator
        fields = ['username', 'first_name', 'last_name',
                'email', 'telefon', 'tara', 'judet',
                'oras', 'strada', 'password1', 'password2']
    
    def clean_telefon(self):
        telefon = self.cleaned_data['telefon']

        if not telefon.isdigit() or len(telefon) != 10:
            raise forms.ValidationError("Telefonul trebuie sa contina 10 cifre.")

        return telefon

    def clean_tara(self):
        tara = self.cleaned_data['tara']

        if tara and not tara.replace(" ", "").isalpha():
            raise forms.ValidationError("Tara trebuie sa contina doar litere.")

        return tara

    def clean_oras(self):
        oras = self.cleaned_data['oras']

        if oras and not oras.replace(" ", "").replace("-", "").isalpha():
            raise forms.ValidationError("Orasul trebuie sa contina doar litere, spatii sau cratime.")

        return oras
        
class FormularAutentificare(AuthenticationForm):
    ramane_logat = forms.BooleanField(
        required=False,
        label="Tine-ma minte"
    )
    
class FormularEditareProfil(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Prenume")
    last_name = forms.CharField(max_length=150, label="Nume")
    email = forms.EmailField(required=True)
    telefon = forms.CharField(max_length=15)

    tara = forms.CharField(max_length=50, required=False)
    judet = forms.CharField(max_length=50, required=False)
    oras = forms.CharField(max_length=50, required=False)
    strada = forms.CharField(max_length=150, required=False)

    class Meta:
        model = Utilizator
        fields = ['username', 'first_name', 'last_name',
                'email', 'telefon', 'tara', 'judet',
                'oras', 'strada']

    def clean_telefon(self):
        return FormularInregistrare.clean_telefon(self)

    def clean_tara(self):
        return FormularInregistrare.clean_tara(self)

    def clean_oras(self):
        return FormularInregistrare.clean_oras(self)            