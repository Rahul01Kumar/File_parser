import csv
import json
import os
import time
from typing import Dict, Any, List
from django.core.files.storage import default_storage
from .models import File

class FileParser:
    """Utility class for parsing different file types"""
    
    @staticmethod
    def parse_csv(file_path: str, file_obj: File) -> Dict[str, Any]:
        """Parse CSV file with progress tracking"""
        try:
            file_obj.update_status('processing')
            file_obj.update_progress(10)
            
            # Read CSV file
            data = []
            total_rows = 0
            
            # First pass to count rows
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                total_rows = sum(1 for row in reader)
            
            file_obj.update_progress(20)
            
            # Second pass to read data
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                headers = reader.fieldnames
                
                for i, row in enumerate(reader):
                    data.append(row)
                    
                    # Update progress every 10% or every 100 rows
                    if i % max(1, total_rows // 10) == 0:
                        progress = 20 + int((i / total_rows) * 70)
                        file_obj.update_progress(progress)
            
            file_obj.update_progress(90)
            
            result = {
                'type': 'csv',
                'headers': headers,
                'total_rows': len(data),
                'data': data[:1000],  # Limit to first 1000 rows for response
                'has_more': len(data) > 1000
            }
            
            file_obj.update_progress(100)
            file_obj.update_status('ready')
            
            return result
            
        except Exception as e:
            file_obj.update_status('failed', str(e))
            raise
    
    @staticmethod
    def parse_excel(file_path: str, file_obj: File) -> Dict[str, Any]:
        """Parse Excel file with progress tracking"""
        try:
            file_obj.update_status('processing')
            file_obj.update_progress(10)
            
            # Lazy import to avoid hard dependency when not needed
            import pandas as pd

            # Read Excel file
            excel_file = pd.ExcelFile(file_path)
            sheets = {}
            
            file_obj.update_progress(30)
            
            for i, sheet_name in enumerate(excel_file.sheet_names):
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert DataFrame to dictionary
                sheet_data = {
                    'headers': df.columns.tolist(),
                    'total_rows': len(df),
                    'data': df.head(1000).to_dict('records'),  # Limit to first 1000 rows
                    'has_more': len(df) > 1000
                }
                
                sheets[sheet_name] = sheet_data
                
                # Update progress
                progress = 30 + int((i + 1) / len(excel_file.sheet_names) * 60)
                file_obj.update_progress(progress)
            
            result = {
                'type': 'excel',
                'sheets': sheets,
                'total_sheets': len(sheets)
            }
            
            file_obj.update_progress(100)
            file_obj.update_status('ready')
            
            return result
            
        except Exception as e:
            file_obj.update_status('failed', str(e))
            raise
    
    @staticmethod
    def parse_text(file_path: str, file_obj: File) -> Dict[str, Any]:
        """Parse text file with progress tracking"""
        try:
            file_obj.update_status('processing')
            file_obj.update_progress(10)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            file_obj.update_progress(50)
            
            # Split into lines
            lines = content.split('\n')
            
            result = {
                'type': 'text',
                'total_lines': len(lines),
                'content': content[:10000],  # Limit to first 10KB
                'has_more': len(content) > 10000,
                'line_count': len(lines)
            }
            
            file_obj.update_progress(100)
            file_obj.update_status('ready')
            
            return result
            
        except Exception as e:
            file_obj.update_status('failed', str(e))
            raise
    
    @staticmethod
    def parse_file(file_obj: File) -> Dict[str, Any]:
        """Main parsing method that determines file type and calls appropriate parser"""
        try:
            file_path = file_obj.original_file.path
            
            # Get file extension
            extension = file_obj.get_file_extension()
            
            # Parse based on file type
            if extension in ['.csv']:
                return FileParser.parse_csv(file_path, file_obj)
            elif extension in ['.xlsx', '.xls']:
                return FileParser.parse_excel(file_path, file_obj)
            elif extension in ['.txt', '.log']:
                return FileParser.parse_text(file_path, file_obj)
            else:
                # Try to parse as CSV if unknown type
                return FileParser.parse_csv(file_path, file_obj)
                
        except Exception as e:
            file_obj.update_status('failed', str(e))
            raise

def parse_file_async(file_id: str):
    """Async function to parse file (simulates background processing)"""
    try:
        file_obj = File.objects.get(id=file_id)
        
        # Simulate processing delay
        time.sleep(2)
        
        # Parse the file
        parsed_content = FileParser.parse_file(file_obj)
        
        # Store parsed content
        file_obj.set_parsed_content(parsed_content)
        
    except File.DoesNotExist:
        pass
    except Exception as e:
        try:
            file_obj = File.objects.get(id=file_id)
            file_obj.update_status('failed', str(e))
        except:
            pass

