
import piexif
from PIL import Image


def convert_to_degrees(value):
    """Convert EXIF GPS coordinates to decimal degrees."""

    degrees = float(value[0][0]) / float(value[0][1])
    minutes = float(value[1][0]) / float(value[1][1])
    seconds = float(value[2][0]) / float(value[2][1])

    return degrees + (minutes / 60) + (seconds / 3600)


def extract_gps(image_file):
    """Extract GPS coordinates from image EXIF metadata."""

    try:
        image_file.seek(0)
        image = Image.open(image_file)

        exif_data = image.info.get("exif")

        if not exif_data:
            return None, None

        exif_dict = piexif.load(exif_data)
        gps = exif_dict.get("GPS", {})

        latitude = gps.get(piexif.GPSIFD.GPSLatitude)
        latitude_ref = gps.get(piexif.GPSIFD.GPSLatitudeRef)

        longitude = gps.get(piexif.GPSIFD.GPSLongitude)
        longitude_ref = gps.get(piexif.GPSIFD.GPSLongitudeRef)

        if not all([latitude, latitude_ref, longitude, longitude_ref]):
            return None, None

        lat = convert_to_degrees(latitude)
        lon = convert_to_degrees(longitude)

        if latitude_ref.decode() == "S":
            lat = -lat

        if longitude_ref.decode() == "W":
            lon = -lon

        return lat, lon

    except Exception:
        return None, None


def validate_coordinates(latitude, longitude):
    """Check whether coordinates are geographically valid."""

    try:
        latitude = float(latitude)
        longitude = float(longitude)

        if not (-90 <= latitude <= 90):
            return False

        if not (-180 <= longitude <= 180):
            return False

        return True

    except (TypeError, ValueError):
        return False
