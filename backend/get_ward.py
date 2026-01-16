import requests

def get_ward(lat,lon):
    BASE_URL=f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=jsonv2"
    address_details=requests.get(BASE_URL)
    print(BASE_URL)
    return address_details
