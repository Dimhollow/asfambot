import pandas as pd
import os
from typing import List, Dict, Any
from datetime import datetime
import re


class ExcelProcessor:
    def __init__(self):
        self.data = None
        self.month_year = None
    
    def load_excel_file(self, file_path: str) -> bool:
        """Load and process the Excel file"""
        try:
            # Read the Excel file - try different header positions
            for header_row in [3, 4, 5]:
                try:
                    df = pd.read_excel(file_path, sheet_name='Verrechenbare Posten Export', header=header_row)
                    # Check if we have the expected columns
                    if 'Klient' in df.columns and 'Pat.-Nr' in df.columns:
                        print(f"✅ Successfully loaded Excel file with header row {header_row}")
                        # Extract month and year from the header
                        self._extract_month_year(file_path)
                        
                        # Clean the data
                        self._clean_data(df)
                        return True
                    else:
                        print(f"⚠️  Header row {header_row} doesn't have expected columns")
                except Exception as e:
                    print(f"⚠️  Failed with header row {header_row}: {e}")
                    continue
            
            print("❌ Could not find proper data structure in Excel file")
            return False
            
        except Exception as e:
            print(f"Error loading Excel file: {e}")
            return False
    
    def _extract_month_year(self, file_path: str):
        """Extract month and year from filename or data"""
        # First try to extract from the Excel file content (cell A3 with "Export Monat:")
        try:
            # Read the first few rows to find the "Export Monat:" field
            df_header = pd.read_excel(file_path, sheet_name='Verrechenbare Posten Export', header=None, nrows=5)
            
            # Look for "Export Monat:" in the first column
            for idx, row in df_header.iterrows():
                if len(row) > 0 and pd.notna(row[0]) and "Export Monat:" in str(row[0]):
                    # Extract the date part (e.g., "2025-09")
                    date_match = re.search(r'(\d{4})-(\d{2})', str(row[0]))
                    if date_match:
                        year = int(date_match.group(1))
                        month = int(date_match.group(2))
                        self.month_year = (year, month)
                        print(f"✅ Extracted month/year from Excel content: {year}-{month:02d}")
                        return
        except Exception as e:
            print(f"⚠️  Could not extract month/year from Excel content: {e}")
        
        # Fallback: Try to extract from filename
        filename = os.path.basename(file_path)
        match = re.search(r'(\d{4})_(\d{2})', filename)
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            self.month_year = (year, month)
            print(f"✅ Extracted month/year from filename: {year}-{month:02d}")
            return
        
        print("❌ Could not extract month/year from file. Please ensure the file contains 'Export Monat: YYYY-MM' in cell A3")
    
    def _clean_data(self, df: pd.DataFrame):
        """Clean and structure the data"""
        print(f"🔍 Raw DataFrame shape: {df.shape}")
        print(f"🔍 DataFrame columns: {list(df.columns)}")
        
        # Remove empty rows and columns
        df = df.dropna(how='all')
        
        # Remove unnamed columns (only if columns are strings)
        valid_columns = []
        for col in df.columns:
            if isinstance(col, str) and not col.startswith('Unnamed'):
                valid_columns.append(col)
            elif not isinstance(col, str):
                # Keep non-string columns (like datetime objects)
                valid_columns.append(col)
        
        df = df[valid_columns]
        
        print(f"🔍 After cleaning shape: {df.shape}")
        print(f"🔍 After cleaning columns: {list(df.columns)}")
        
        # Identify date columns (columns that look like dates)
        date_columns = []
        for col in df.columns:
            if isinstance(col, str) and re.match(r'\d{4}-\d{2}-\d{2}', str(col)):
                date_columns.append(col)
            elif isinstance(col, datetime):
                date_columns.append(col)
        
        print(f"🔍 Found date columns: {date_columns}")
        
        # Process each row and group by patient
        patient_dict = {}
        for idx, (_, row) in enumerate(df.iterrows()):
            print(f"🔍 Processing row {idx}: {row.get('Klient', 'N/A')}")
            
            # Skip rows that don't have proper patient data
            if pd.isna(row.get('Klient')) or pd.isna(row.get('Pat.-Nr')):
                print(f"  ⏭️  Skipping row {idx} - missing patient data")
                continue
            
            patient_name = str(row['Klient']).strip()
            patient_number = str(row['Pat.-Nr'])
            tariff = str(row.get('Tarif', '')).lower().strip()
            
            print(f"  ✅ Patient: {patient_name}, Tariff: {tariff}")
            
            # Create patient key
            patient_key = f"{patient_name}_{patient_number}"
            
            # Initialize patient data if not exists
            if patient_key not in patient_dict:
                patient_dict[patient_key] = {
                    'name': patient_name,
                    'patient_number': patient_number,
                    'birth_date': str(row.get('geb.', '')),
                    'tariffs': {},  # Will store data for each tariff
                    'unit': str(row.get('Einheit', ''))
                }
            
            # Extract daily data for this tariff
            tariff_data = {}
            for date_col in date_columns:
                value = row.get(date_col)
                if pd.notna(value) and value != 0:
                    # Convert date to day number (01, 02, etc.)
                    if isinstance(date_col, str):
                        day_match = re.search(r'\d{4}-\d{2}-(\d{2})', date_col)
                        if day_match:
                            day = day_match.group(1)
                            tariff_data[f'day_{int(day)}'] = float(value)
                            print(f"    📅 Day {day}: {value}")
                    elif isinstance(date_col, datetime):
                        day = date_col.strftime('%d')
                        tariff_data[f'day_{int(day)}'] = float(value)
                        print(f"    📅 Day {day}: {value}")
                elif pd.notna(value) and value == 0:
                    print(f"    ⏭️  Day {date_col}: value is 0 (skipping)")
                else:
                    print(f"    ⏭️  Day {date_col}: no data")
            
            # Store tariff data
            patient_dict[patient_key]['tariffs'][tariff] = tariff_data
        
        # Convert to list format for compatibility
        processed_data = []
        for patient_key, patient_data in patient_dict.items():
            # For each tariff, create a separate patient entry
            for tariff, tariff_data in patient_data['tariffs'].items():
                processed_data.append({
                    'name': patient_data['name'],
                    'patient_number': patient_data['patient_number'],
                    'birth_date': patient_data['birth_date'],
                    'tariff': tariff,
                    'unit': patient_data['unit'],
                    **tariff_data  # Spread the daily data directly into the patient object
                })
        
        self.data = processed_data
        print(f"✅ Processed {len(self.data)} patient-tariff combinations")
    
    def get_patients_by_tariff(self, tariff: str) -> List[Dict]:
        """Get all patients for a specific tariff"""
        if not self.data:
            return []
        
        return [patient for patient in self.data if patient['tariff'] == tariff.lower()]
    
    def get_all_patients(self) -> List[Dict]:
        """Get all patients"""
        return self.data if self.data else []
    
    def get_unique_patients(self) -> List[str]:
        """Get list of unique patient names"""
        if not self.data:
            return []
        
        return list(set([patient['name'] for patient in self.data]))
    
    def get_month_year(self) -> tuple:
        """Get the month and year for the data"""
        return self.month_year if self.month_year else (datetime.now().year, datetime.now().month)
    
    def get_days_with_data(self) -> List[str]:
        """Get all days that have data for any patient"""
        if not self.data:
            return []
        
        days = set()
        for patient in self.data:
            # Look for day_* keys in the patient data
            for key in patient.keys():
                if key.startswith('day_'):
                    days.add(key)
        
        return sorted(list(days))
    
    def validate_data(self) -> Dict[str, Any]:
        """Validate the processed data"""
        if not self.data:
            return {'valid': False, 'errors': ['No data loaded']}
        
        errors = []
        warnings = []
        
        # Check for required fields
        for i, patient in enumerate(self.data):
            if not patient['name']:
                errors.append(f"Patient at index {i} has no name")
            if not patient['patient_number']:
                errors.append(f"Patient {patient['name']} has no patient number")
            if not patient['tariff']:
                errors.append(f"Patient {patient['name']} has no tariff")
            if patient['tariff'] not in ['a', 'b', 'c']:
                warnings.append(f"Patient {patient['name']} has unusual tariff: {patient['tariff']}")
        
        # Check for month/year
        if not self.month_year:
            warnings.append("Could not determine month/year from file")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def print_summary(self):
        """Print a summary of the loaded data"""
        if not self.data:
            print("No data loaded")
            return
        
        validation = self.validate_data()
        
        print("=== Excel Data Summary ===")
        print(f"Total patients: {len(self.data)}")
        print(f"Month/Year: {self.get_month_year()}")
        print(f"Days with data: {len(self.get_days_with_data())}")
        
        # Count by tariff
        tariff_counts = {}
        for patient in self.data:
            tariff = patient['tariff']
            tariff_counts[tariff] = tariff_counts.get(tariff, 0) + 1
        
        print("Patients by tariff:")
        for tariff, count in tariff_counts.items():
            print(f"  Tariff {tariff.upper()}: {count} patients")
        
        # Validation results
        if validation['errors']:
            print("\nErrors:")
            for error in validation['errors']:
                print(f"  ✗ {error}")
        
        if validation['warnings']:
            print("\nWarnings:")
            for warning in validation['warnings']:
                print(f"  ⚠ {warning}")
        
        if validation['valid'] and not validation['warnings']:
            print("\n✓ Data is valid and ready for processing")


def select_excel_file() -> str:
    """Interactive Excel file selection"""
    print("=== Excel File Selection ===")
    
    # List Excel files in current directory
    excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx')]
    
    if not excel_files:
        print("No Excel files found in current directory.")
        return ""
    
    print("Available Excel files:")
    for i, file in enumerate(excel_files, 1):
        print(f"{i}. {file}")
    
    while True:
        try:
            choice = input(f"\nSelect file (1-{len(excel_files)}): ").strip()
            if not choice:
                return ""
            
            index = int(choice) - 1
            if 0 <= index < len(excel_files):
                return excel_files[index]
            else:
                print(f"Please enter a number between 1 and {len(excel_files)}")
        except ValueError:
            print("Please enter a valid number")


if __name__ == "__main__":
    # Test the Excel processor
    processor = ExcelProcessor()
    file_path = select_excel_file()
    
    if file_path:
        if processor.load_excel_file(file_path):
            processor.print_summary()
        else:
            print("Failed to load Excel file")
    else:
        print("No file selected")
