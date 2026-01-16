
from bs4 import BeautifulSoup
import json
import re

# Read the HTML file
with open('/home/praveen/Projects/B2L/index.html', 'r') as f:
    contents = f.read()

# Parse the HTML
soup = BeautifulSoup(contents, 'lxml')

# Find all the tab content divs
zones = soup.find_all('div', class_='tabcontent')

councillors = []
domain = 'https://chennaicorporation.gov.in'

for zone in zones:
    zone_id = zone.get('id', '')
    zone_number = None
    if 'Zone' in zone_id:
        match = re.search(r'(\d+)', zone_id)
        if match:
            zone_number = int(match.group(1))

    for councillor_div in zone.find_all('div', class_='who-border-line'):
        councillor_details = {}
        
        councillor_details['zone_number'] = zone_number
        
        name_tag = councillor_div.find('h5', class_='who-is-subtitle')
        if name_tag:
            councillor_details['name'] = name_tag.text.strip()
        
        ward_description_tag = name_tag.find_next_sibling('p') if name_tag else None
        if ward_description_tag:
            ward_text = ward_description_tag.text.strip()
            councillor_details['ward_description'] = ward_text
            
            # Extract ward number if present
            match = re.search(r'Ward (\d+)', ward_text)
            if match:
                councillor_details['ward_number'] = int(match.group(1))
            else:
                councillor_details['ward_number'] = None # Or keep as string if title

        phone_tag = councillor_div.find('img', class_='who-phone-icon')
        if phone_tag:
            phone_p_tag = phone_tag.find_parent('p')
            if phone_p_tag:
                councillor_details['phone'] = phone_p_tag.text.strip()

        email_tag = councillor_div.find('img', class_='email')
        if email_tag:
            email_p_tag = email_tag.find_parent('p')
            if email_p_tag:
                councillor_details['email'] = email_p_tag.text.strip()

        img_tag = councillor_div.find('img', class_='user-pic')
        if img_tag and img_tag.has_attr('src'):
            relative_url = img_tag['src']
            if relative_url.strip():
                councillor_details['image_url'] = domain + relative_url
            else:
                councillor_details['image_url'] = None
        
        if councillor_details.get('name'):
            councillors.append(councillor_details)

# Save the data to a JSON file
with open('potholememer/councillors_scraped.json', 'w') as f:
    json.dump(councillors, f, indent=4)

print(f"Successfully scraped {len(councillors)} councillor details and saved to potholeshamer/councillors_scraped.json")
