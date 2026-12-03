from django import forms
from core.forms import ImageValidationMixin
from .models import Movie, Review, MovieImage
class MovieForm(ImageValidationMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["title"].widget.attrs["placeholder"] = "Movie title"
            self.fields["description"].widget.attrs["placeholder"] = "Write a short synopsis..."
            self.fields["release_year"].widget.attrs["placeholder"] = "YYYY"
            self.fields["featured_image"].help_text = "Upload a poster or photograph (up to 10 MB)."

    class Meta:
        model = Movie
        fields = ['title', 'description', 'release_year', 'category', 'age_rating', 'cast', 'featured_image']
        widgets = {'description': forms.Textarea(attrs={'rows': 5}), 'cast': forms.CheckboxSelectMultiple()}
        help_texts = {'cast': 'Select everyone who appears in this film.', 'featured_image': 'Upload a real poster or photograph (up to 10 MB). Leave unchanged to keep the current image.'}
class ReviewForm(forms.ModelForm):
    score = forms.TypedChoiceField(choices=[(n, str(n)) for n in range(1, 6)], coerce=int, widget=forms.RadioSelect, label="Your score · out of 5")
    class Meta:
        model = Review
        fields = ['score', 'text']
        widgets = {'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What stayed with you after the credits?'}), 'score': forms.RadioSelect()}
        labels = {'text': 'Your perspective', 'score': 'Your score · out of 5'}
class GalleryForm(ImageValidationMixin, forms.ModelForm):
    class Meta:
        model = MovieImage
        fields = ['image']
