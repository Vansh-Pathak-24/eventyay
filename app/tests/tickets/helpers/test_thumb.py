import pytest
from eventyay.helpers.thumb import get_sizes
from PIL import Image


@pytest.mark.parametrize(
    'size,imgsize,expected_scale,expected_crop',
    [
        # Horizontal stretch: target width > source width
        ('60x60^', (40, 100), (40, 100), (0, 30, 40, 70)),
        ('200x50^', (100, 100), (100, 100), (0, 37, 100, 62)),
        # Vertical stretch: target height > source height
        ('60x60^', (100, 40), (100, 40), (30, 0, 70, 40)),
        ('50x200^', (100, 100), (100, 100), (37, 0, 62, 100)),
        # Normal downscaling
        ('60x60^', (120, 240), (60, 120), (0, 30, 60, 90)),
        ('60x60^', (240, 120), (120, 60), (30, 0, 90, 60)),
        # Small images (no upscaling on either axis)
        ('200x200^', (40, 40), (40, 40), (0, 0, 40, 40)),
        ('200x100^', (50, 50), (50, 50), (0, 12, 50, 37)),
        # Extreme aspect ratios
        ('1000x1^', (10, 10), (10, 10), (0, 4, 10, 5)),
        ('1x1000^', (10, 10), (10, 10), (4, 0, 5, 10)),
    ],
)
def test_get_sizes_crop_no_upscale_or_stretch(size, imgsize, expected_scale, expected_crop):
    scale, crop = get_sizes(size, imgsize)
    assert scale == expected_scale
    assert crop == expected_crop
    assert 1 <= scale[0] <= imgsize[0]
    assert 1 <= scale[1] <= imgsize[1]
    left, top, right, bottom = crop
    assert 0 <= left < right <= scale[0]
    assert 0 <= top < bottom <= scale[1]

    img = Image.new('RGB', imgsize)
    resized = img.resize(scale)
    cropped = resized.crop(crop)
    assert cropped.size == (right - left, bottom - top)


def test_get_sizes_crop_preserves_target_aspect_ratio():
    for size, imgsize in [
        ('60x60^', (40, 100)),
        ('60x60^', (100, 40)),
        ('200x50^', (100, 100)),
        ('50x200^', (100, 100)),
        ('120x80^', (300, 300)),
        ('200x100^', (50, 50)),
    ]:
        target_w, target_h = (int(p) for p in size[:-1].split('x'))
        scale, (left, top, right, bottom) = get_sizes(size, imgsize)
        crop_w, crop_h = right - left, bottom - top
        assert abs(crop_w / crop_h - target_w / target_h) <= max(1 / crop_h, crop_w / (crop_h * crop_h))
        assert abs(left - (scale[0] - right)) <= 1
        assert abs(top - (scale[1] - bottom)) <= 1


def test_get_sizes_without_crop_unchanged():
    assert get_sizes('60x60', (120, 240)) == ((30, 60), None)
    assert get_sizes('60x60', (240, 120)) == ((60, 30), None)
    assert get_sizes('200x200', (40, 40)) == ((40, 40), None)
