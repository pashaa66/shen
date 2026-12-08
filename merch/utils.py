import uuid

from django.core.files.storage import default_storage

_EXT = {'JPEG': 'jpg', 'PNG': 'png', 'WEBP': 'webp'}


def delete_custom_image(path):
    if path and path.startswith('custom/') and default_storage.exists(path):
        default_storage.delete(path)


def save_custom_image(uploaded):
    image_format = uploaded.image.format
    extension = _EXT.get(image_format)
    if not extension:
        raise ValueError('Неподдерживаемый формат изображения.')
    name = f'custom/{uuid.uuid4().hex}.{extension}'
    return default_storage.save(name, uploaded)
