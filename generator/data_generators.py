# generator/data_generators.py

import random
import string
import json
from datetime import datetime, timedelta
from faker import Faker

# Initialize faker
fake = Faker()

# A registry of generator functions by data type
GENERATORS = {}

# Decorator to register generator functions
def register_generator(data_type):
    def decorator(func):
        GENERATORS[data_type] = func
        return func
    return decorator

# Base generation function
def generate_value(data_type, options=None, dependent_values=None):
    """
    Generate a value based on data_type and options
    
    Args:
        data_type: String indicating the type of data to generate
        options: Dict or list of options for the generator
        dependent_values: Dict of values this generator might depend on
    
    Returns:
        Generated value of appropriate type
    """
    generator = GENERATORS.get(data_type)
    
    if generator:
        return generator(options, dependent_values)
    
    # Default for unknown types
    return f"Unknown type: {data_type}"

# Register various generator functions

# Create a counter for sequential IDs
id_counter = 0
@register_generator('unique_id')
def generate_unique_id(options=None, dependent_values=None):
    global id_counter
    id_counter += 1
    return id_counter

@register_generator('username')
def generate_username(options=None, dependent_values=None):
    return fake.user_name()

@register_generator('name')
def generate_name(options=None, dependent_values=None):
    return fake.name()

@register_generator('first_name')
def generate_first_name(options=None, dependent_values=None):
    return fake.first_name()

@register_generator('last_name')
def generate_last_name(options=None, dependent_values=None):
    return fake.last_name()

@register_generator('email')
def generate_email(options=None, dependent_values=None):
    return fake.email()

@register_generator('phone_number')
def generate_phone_number(options=None, dependent_values=None):
    main_digits = ''.join(random.choices('0123456789', k=9))
    # Format as UK mobile number
    return f"+44 7{main_digits[:3]} {main_digits[3:]}"

@register_generator('address')
def generate_address(options=None, dependent_values=None):
    return fake.address()

@register_generator('integer_range')
def generate_integer_range(options=None, dependent_values=None):
    if not options:
        return random.randint(1, 100)
    
    min_val = options.get('min', 1)
    max_val = options.get('max', 100)
    return random.randint(min_val, max_val)

@register_generator('float_range')
def generate_float_range(options=None, dependent_values=None):
    if not options:
        return round(random.uniform(0, 1), 2)
    
    min_val = options.get('min', 0)
    max_val = options.get('max', 1)
    return round(random.uniform(min_val, max_val), 2)

@register_generator('choice')
def generate_choice(options=None, dependent_values=None):
    if not options or not isinstance(options, list):
        return "No options provided"
    
    return random.choice(options)

@register_generator('choice_multiple')
def generate_choice_multiple(options=None, dependent_values=None):
    if not options or not isinstance(options, list):
        return []
    
    # Default to 3 items if possible, otherwise as many as we have
    num_to_select = min(3, len(options))
    return random.sample(options, num_to_select)

@register_generator('dependent_choice')
def generate_dependent_choice(options=None, dependent_values=None):
    if not options:
        return "Missing options"
    
    # Case 1: For country/state/city hierarchy
    if isinstance(options, dict) and any(key in ["USA", "Australia", "Canada", "Germany", "Pakistan", "India"] for key in options.keys()):
        # This is likely a geographic hierarchy (country/state/city)
        
        # CASE: If this is "state" and we have "country" already selected
        if 'country' in dependent_values:
            country = dependent_values.get('country')
            if country in options:
                # For state: options[country] is a list of states
                if isinstance(options[country], list):
                    return random.choice(options[country])
                # For city: options[country] is a dict of states->cities
                elif isinstance(options[country], dict):
                    # If we have state, pick a city from that state
                    if 'state' in dependent_values:
                        state = dependent_values.get('state')
                        if state in options[country]:
                            return random.choice(options[country][state])
                    # If we only have country but no state, pick a city from any state in this country
                    else:
                        all_cities = []
                        for state_cities in options[country].values():
                            if isinstance(state_cities, list):
                                all_cities.extend(state_cities)
                        if all_cities:
                            return random.choice(all_cities)
        
        # CASE: If this is "city" and we have "state" already selected (but maybe not country)
        elif 'state' in dependent_values:
            state = dependent_values.get('state')
            # Look through all countries to find this state
            for country, country_data in options.items():
                if isinstance(country_data, dict) and state in country_data:
                    return random.choice(country_data[state])
        
        # CASE: No dependencies or dependencies not found - pick any random value
        # Flatten all possible values
        all_values = []
        for key, value in options.items():
            if isinstance(value, list):  # For state lists
                all_values.extend(value)
            elif isinstance(value, dict):  # For city dicts
                for sublist in value.values():
                    if isinstance(sublist, list):
                        all_values.extend(sublist)
        
        if all_values:
            return random.choice(all_values)
    
    # Case 2: For other dependent choices like job_position -> department
    elif isinstance(options, dict):
        # If we have the parent value, use it
        for parent_value, choices in options.items():
            if parent_value in dependent_values.values():
                return random.choice(choices)
        
        # No parent found, pick from any category
        all_choices = []
        for choices in options.values():
            if isinstance(choices, list):
                all_choices.extend(choices)
        
        if all_choices:
            return random.choice(all_choices)
    
    return "No valid options found"

@register_generator('boolean')
def generate_boolean(options=None, dependent_values=None):
    return random.choice([True, False])

@register_generator('date_past')
def generate_date_past(options=None, dependent_values=None):
    return fake.date_time_between(start_date='-30y', end_date='now').strftime('%Y-%m-%d')

@register_generator('date_future')
def generate_date_future(options=None, dependent_values=None):
    return fake.date_time_between(start_date='now', end_date='+10y').strftime('%Y-%m-%d')

@register_generator('date_year_past')
def generate_date_year_past(options=None, dependent_values=None):
    return fake.date_time_between(start_date='-40y', end_date='now').strftime('%Y')

@register_generator('timestamp')
def generate_timestamp(options=None, dependent_values=None):
    return fake.date_time_between(start_date='-5y', end_date='now').isoformat()

@register_generator('language')
def generate_language(options=None, dependent_values=None):
    return fake.language_name()

@register_generator('color')
def generate_color(options=None, dependent_values=None):
    return fake.color_name()

@register_generator('url')
def generate_url(options=None, dependent_values=None):
    return fake.url()

@register_generator('text')
def generate_text(options=None, dependent_values=None):
    length = 200
    if options and 'length' in options:
        length = options['length']
    return fake.text(max_nb_chars=length)

@register_generator('text_list')
def generate_text_list(options=None, dependent_values=None):
    return [fake.paragraph() for _ in range(5)]

@register_generator('latitude')
def generate_latitude(options=None, dependent_values=None):
    return float(fake.latitude())

@register_generator('longitude')
def generate_longitude(options=None, dependent_values=None):
    return float(fake.longitude())

@register_generator('postal_code')
def generate_postal_code(options=None, dependent_values=None):
    return fake.postcode()

@register_generator('timezone')
def generate_timezone(options=None, dependent_values=None):
    return fake.timezone()

@register_generator('unique_integer_range')
def generate_unique_integer_range(options=None, dependent_values=None):
    if not options:
        return random.randint(1000, 9999)
    
    min_val = options.get('min', 1000)
    max_val = options.get('max', 9999)
    return random.randint(min_val, max_val)

@register_generator('custom_string')
def generate_custom_string(options=None, dependent_values=None):
    # Generate a string with 3 uppercase letters and 6 digits
    letters = ''.join(random.choices(string.ascii_uppercase, k=3))
    digits = ''.join(random.choices(string.digits, k=6))
    return f"{letters}{digits}"

@register_generator('material')
def generate_material(options=None, dependent_values=None):
    materials = ["Wood", "Metal", "Plastic", "Glass", "Leather", "Cotton", "Wool", "Silk", "Ceramic", "Stone"]
    return random.choice(materials)

@register_generator('dimensions')
def generate_dimensions(options=None, dependent_values=None):
    return {
        "height": round(random.uniform(19, 399), 1),
        "width": round(random.uniform(19, 399), 1),
        "length": round(random.uniform(19, 399), 1)
    }

@register_generator('time_hour')
def generate_time_hour(options=None, dependent_values=None):
    hour = random.randint(1, 12)
    minute = random.randint(0, 59)
    period = random.choice(["AM", "PM"])
    return f"{hour:02d}:{minute:02d} {period}"

@register_generator('venue')
def generate_venue(options=None, dependent_values=None):
    venue_types = ["Hall", "Center", "Stadium", "Arena", "Park", "Theater", "Auditorium", "Convention Center"]
    city = fake.city()
    venue_type = random.choice(venue_types)
    return f"{city} {venue_type}"

@register_generator('slug')
def generate_slug(options=None, dependent_values=None):
    return fake.slug()

@register_generator('reaction_list')
def generate_reaction_list(options=None, dependent_values=None):
    return {
        "like": random.randint(30, 10000),
        "love": random.randint(30, 10000),
        "care": random.randint(30, 10000),
        "angry": random.randint(30, 10000),
        "sad": random.randint(30, 10000),
        "wow": random.randint(30, 10000)
    }

@register_generator('product_categories_list')
def generate_product_categories_list(options=None, dependent_values=None):
    categories = ["Electronics", "Clothing", "Home & Kitchen", "Sports"]
    return random.sample(categories, random.randint(1, len(categories)))

@register_generator('product_subcategories_list')
def generate_product_subcategories_list(options=None, dependent_values=None):
    subcategories = [
        "Mobile Phones", "Laptops", "Cameras", "Televisions",
        "Men's Wear", "Women's Wear", "Kid's Wear", "Footwear",
        "Furniture", "Appliances", "Decor", "Cookware",
        "Indoor", "Outdoor", "Fitness Equipments", "Sportswear"
    ]
    return random.sample(subcategories, random.randint(1, min(5, len(subcategories))))

@register_generator('brands')
def generate_brands(options=None, dependent_values=None):
    brands = ["Tony", "Mike", "Badidas", "Folex", "Ramsung", "Xanon", "Coenix", "Zarmani", "Rabbit", "Penguin"]
    return random.sample(brands, random.randint(1, min(3, len(brands))))

# Custom fixed value generators
@register_generator('fixed_integer')
def generate_fixed_integer(options=None, dependent_values=None):
    if options and 'value' in options:
        return int(options['value'])
    return 0

@register_generator('fixed_float')
def generate_fixed_float(options=None, dependent_values=None):
    if options and 'value' in options:
        return float(options['value'])
    return 0.0

@register_generator('fixed_text')
def generate_fixed_text(options=None, dependent_values=None):
    if options and 'value' in options:
        return options['value']
    return ""

# Custom range generators
@register_generator('custom_integer_range')
def generate_custom_integer_range(options=None, dependent_values=None):
    if options and 'min' in options and 'max' in options:
        try:
            min_val = int(options['min'])
            max_val = int(options['max'])
            return random.randint(min_val, max_val)
        except (ValueError, TypeError):
            pass
    return random.randint(1, 100)

@register_generator('custom_float_range')
def generate_custom_float_range(options=None, dependent_values=None):
    if options and 'min' in options and 'max' in options:
        try:
            min_val = float(options['min'])
            max_val = float(options['max'])
            return round(random.uniform(min_val, max_val), 2)
        except (ValueError, TypeError):
            pass
    return round(random.uniform(0, 1), 2)

@register_generator('custom_item_from_list')
def generate_custom_item_from_list(options=None, dependent_values=None):
    if options and 'items' in options and options['items']:
        items = options['items']
        if isinstance(items, str):
            items = [item.strip() for item in items.split(',')]
        return random.choice(items)
    return "No items provided"

# Main function to generate multiple records
def generate_records(attributes, count=10, custom_attributes=None):
    """
    Generate multiple records with specified attributes
    
    Args:
        attributes: List of Attribute objects to include in each record
        count: Number of records to generate
        custom_attributes: List of dictionaries with custom attributes info
        
    Returns:
        List of dictionaries with generated data
    """
    records = []
    
    for _ in range(count):
        record = {}
        
        # Keep track of values that might be dependencies for other attributes
        dependent_values = {}
        
        # Generate values for each attribute
        for attr in attributes:
            attr_type = attr.attribute_type
            
            # Generate the value
            value = generate_value(
                attr_type.data_type, 
                attr_type.options,
                dependent_values
            )
            
            # Store in record
            record[attr.name] = value
            
            # Also store with attribute ID for potential dependencies
            dependent_values[attr.name] = value
            dependent_values[attr_type.name] = value
        
        # Add custom attributes if provided
        if custom_attributes:
            for custom_attr in custom_attributes:
                name = custom_attr.get('name')
                data_type = custom_attr.get('data_type')
                options = custom_attr.get('options')
                
                if name and data_type:
                    record[name] = generate_value(data_type, options, dependent_values)
        
        records.append(record)
    
    return records 