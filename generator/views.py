from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from .models import Attribute, AttributeType
from .data_generators import generate_records
import json
import pandas as pd
import io
from collections import defaultdict

def generate_data_view(request):
    # Check if the form was submitted
    if request.method == 'POST':
        # Get form data
        dataset_name = request.POST.get('dataset_name', 'data')
        record_count = int(request.POST.get('record_count', 10))
        export_format = request.POST.get('export_format', 'json')
        action = request.POST.get('action', 'generate')
        selected_attribute_ids = request.POST.getlist('selected_attributes')
        
        # Limit record count to reasonable range
        record_count = max(1, min(record_count, 1000))
        
        # Process custom attributes
        custom_attributes = []
        for key in request.POST:
            if key.startswith('custom_attr_name_'):
                index = key.split('_')[-1]
                attr_name = request.POST.get(f'custom_attr_name_{index}', '')
                attr_type = request.POST.get(f'custom_attr_type_{index}', '')
                
                if attr_name and attr_type:
                    custom_attr = {
                        'name': attr_name,
                        'data_type': attr_type,
                        'options': {}
                    }
                    
                    # Handle different types of custom attributes
                    if attr_type == 'fixed_integer':
                        value = request.POST.get(f'custom_option_value_{index}', 0)
                        custom_attr['options'] = {'value': value}
                    elif attr_type == 'fixed_float':
                        value = request.POST.get(f'custom_option_value_{index}', 0.0)
                        custom_attr['options'] = {'value': value}
                    elif attr_type == 'fixed_text':
                        value = request.POST.get(f'custom_option_value_{index}', '')
                        custom_attr['options'] = {'value': value}
                    elif attr_type == 'custom_integer_range':
                        min_val = request.POST.get(f'custom_option_min_{index}', 1)
                        max_val = request.POST.get(f'custom_option_max_{index}', 100)
                        custom_attr['options'] = {'min': min_val, 'max': max_val}
                    elif attr_type == 'custom_float_range':
                        min_val = request.POST.get(f'custom_option_min_{index}', 0.0)
                        max_val = request.POST.get(f'custom_option_max_{index}', 1.0)
                        custom_attr['options'] = {'min': min_val, 'max': max_val}
                    elif attr_type == 'custom_item_from_list':
                        items = request.POST.get(f'custom_option_items_{index}', '')
                        custom_attr['options'] = {'items': items}
                    
                    custom_attributes.append(custom_attr)
        
        # Get the selected attributes
        selected_attributes = Attribute.objects.select_related('attribute_type').filter(id__in=selected_attribute_ids)
        
        # Generate data
        generated_data = generate_records(selected_attributes, record_count, custom_attributes)
        
        # Prepare the response data
        response_data = {dataset_name: generated_data}
        
        # Handle export based on action and format
        if action == 'export':
            if export_format == 'json':
                # Create a JSON file for download
                response = HttpResponse(
                    json.dumps(response_data, indent=2),
                    content_type='application/json'
                )
                response['Content-Disposition'] = f'attachment; filename="{dataset_name}.json"'
                return response
            
            elif export_format == 'csv':
                # Convert to DataFrame and then to CSV
                df = pd.json_normalize(generated_data)
                csv_data = df.to_csv(index=False)
                
                response = HttpResponse(csv_data, content_type='text/csv')
                response['Content-Disposition'] = f'attachment; filename="{dataset_name}.csv"'
                return response
            
            elif export_format == 'excel':
                # Convert to DataFrame and then to Excel
                df = pd.json_normalize(generated_data)
                
                # Create a bytes buffer for the Excel file
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name=dataset_name, index=False)
                
                # Set up the response
                excel_buffer.seek(0)
                response = HttpResponse(excel_buffer.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                response['Content-Disposition'] = f'attachment; filename="{dataset_name}.xlsx"'
                return response
        
        # For 'generate' action, return JSON response to display on the page
        return JsonResponse(response_data)
    
    # Regular GET request - show the form
    attributes = Attribute.objects.select_related('attribute_type').all()
    attribute_types = AttributeType.objects.all().order_by('id')
    
    grouped_attrs = defaultdict(list)
    for attr in attributes:
        grouped_attrs[attr.related_to].append(attr)
    
    for category in grouped_attrs:
        grouped_attrs[category].sort(key=lambda x: x.id)
    
    context = {
        'attributes_by_category': dict(grouped_attrs),
        'categories': sorted(grouped_attrs.keys()),
        'attribute_types': attribute_types
    }
    
    return render(request, 'generator/generate_data.html', context)