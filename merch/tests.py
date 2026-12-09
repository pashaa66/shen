from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image

from .forms import AddToCartForm


def image_upload(name='image.jpg', image_format='JPEG', size=(600, 600)):
    image = Image.new('RGB', size, 'white')
    content = BytesIO()
    image.save(content, format=image_format)
    return SimpleUploadedFile(
        name, content.getvalue(), content_type=f'image/{image_format.lower()}'
    )


class AddToCartFormTests(SimpleTestCase):
    def test_rejects_too_small_image(self):
        form = AddToCartForm(
            {'variant': 'custom', 'quantity': 1},
            {'image': image_upload(size=(100, 100))},
            product=type('Product', (), {'allows_text': False})(),
        )
        self.assertFalse(form.is_valid())
        self.assertIn('image', form.errors)

    def test_rejects_too_large_image(self):
        form = AddToCartForm(
            {'variant': 'custom', 'quantity': 1},
            {'image': image_upload(size=(7000, 7000))},
            product=type('Product', (), {'allows_text': False})(),
        )
        self.assertFalse(form.is_valid())
        self.assertIn('image', form.errors)

    def test_accepts_valid_image(self):
        form = AddToCartForm(
            {'variant': 'custom', 'quantity': 1},
            {'image': image_upload()},
            product=type('Product', (), {'allows_text': False})(),
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_literary_club_has_no_variant_or_image_fields(self):
        product = type(
            'Product',
            (),
            {'allows_text': False, 'has_variants': False},
        )()
        form = AddToCartForm({'quantity': 1}, product=product)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertNotIn('variant', form.fields)
        self.assertNotIn('image', form.fields)
