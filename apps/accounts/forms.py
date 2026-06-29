from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User
from ckeditor.widgets import CKEditorWidget

# (English) Registration form for new users. Supports role selection.
# (Hindi) Naye users ke register hone ka form. Yahan user apna role bhi select kar sakta hai.
class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        # Fields to show in the form
        fields = ('first_name', 'last_name', 'username', 'email', 'role')

    def save(self, commit=True):
        """
        (English) Override save method to save extra fields like first_name and role.
        (Hindi) Save method ko override kiya gaya hai taki name aur role bhi save ho jaye.
        """
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        user.email = self.cleaned_data['email']
        
        # Default to CUSTOMER if no role is provided
        user.role = self.cleaned_data.get('role', 'CUSTOMER')
        
        if commit:
            user.save()
        return user


# (English) Form to edit user details in Django Admin.
# (Hindi) Admin panel me user ki details update karne ka form.
class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ('email', 'username', 'first_name', 'last_name', 'role', 'phone_number', 'bio')


# (English) Form for the Admin Custom Newsletter Page
# (Hindi) Admin panel me custom newsletter bhejne ke liye form.
class SendNewsletterForm(forms.Form):
    # (English) The subject line of the email
    # (Hindi) Email ka subject line
    subject = forms.CharField(
        max_length=255, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email Subject'})
    )
    
    # (English) The main body of the email using CKEditor
    # (Hindi) Email ka main message (CKEditor ke saath taki bold/image add ho sake).
    message = forms.CharField(
        required=True,
        widget=CKEditorWidget()
    )
