import os
import csv
import pdfplumber
import tempfile
import shutil
from pathlib import Path

def pdf_to_csv(input_pdf, temp_dir):
    """Convert tables from PDF to CSV files"""
    print(f"\nProcessing PDF: {input_pdf}")
    
    csv_files = []
    with pdfplumber.open(input_pdf) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            # Extract tables from the page
            tables = page.extract_tables()
            
            for table_num, table in enumerate(tables, 1):
                if not table:  # Skip empty tables
                    continue
                    
                csv_filename = os.path.join(temp_dir, f"table_{page_num}_{table_num}.csv")
                
                # Write table to CSV
                with open(csv_filename, 'w', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    for row in table:
                        # Clean the row data
                        cleaned_row = [str(cell).strip() if cell else '' for cell in row]
                        writer.writerow(cleaned_row)
                csv_files.append(csv_filename)
    
    return csv_files

def process_csv_tables(csv_files, output_csv):
    """Process CSV tables to extract dissolution data"""
    # Store batch data
    batch_data = {}
    
    # Process each CSV file
    for filepath in sorted(csv_files):
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            rows = list(reader)  # Read all rows
            
            # Extract batch information
            batch_number = None
            strength = None
            mean_values = None
            
            # Flags to track what we're reading
            in_dissolution_section = False
            reading_mean = False
            
            for i, row in enumerate(rows):
                if not row:
                    continue
                
                # Look for key information
                if len(row) > 1:
                    first_cell = row[0].strip()
                    
                    if "Batch Number" in first_cell:
                        for r in rows[i:i+3]:  # Look in next few rows
                            if r[1].strip():
                                batch_number = r[1].strip()
                                break
                    
                    elif "Claim/Strength" in first_cell:
                        strength = f"{row[1].strip()} {row[2].strip()}"
                    
                    elif "% Corrected Drug dissolved" in first_cell:
                        in_dissolution_section = True
                        continue
                    
                    elif in_dissolution_section and "Mean" in first_cell:
                        # The mean row contains the values we want
                        mean_values = [cell.strip() for cell in row[1:10]]  # Get first 9 values
                        print(f"Found mean values: {mean_values}")
                        
                        if batch_number and mean_values:
                            batch_data[batch_number] = {
                                'Name of Project': 'Tofacitinib ER Tablets',
                                'Claim/Strength (mg/tablet)': strength or "11 mg/Tablet",
                                'Batch Number': batch_number,
                                'Media': 'pH6.80 Phosphate buffer',
                                'Volume of Medium': '900',
                                'Apparatus': 'Apparatus USP-II',
                                'Rotational speed': '50',
                                'time_points': mean_values
                            }
                            # Reset flags
                            in_dissolution_section = False
                            mean_values = None
    
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    # Write to output CSV
    with open(output_csv, 'w', newline='') as f:
        # Define headers
        headers = ['Name of Project', 'Claim/Strength (mg/tablet)', 'Batch Number', 
                  'Media', 'Volume of Medium', 'Apparatus', 'Rotational speed',
                  '1 hr', '1.5 hr', '2 hr', '2.5 hr', '3 hr', '4 hr', '5 hr', '6 hr', '8 hr']
        
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        
        # Write data
        for batch_num, data in batch_data.items():
            row = {k: data[k] for k in headers if k in data}
            # Add time points
            time_points = ['1 hr', '1.5 hr', '2 hr', '2.5 hr', '3 hr', '4 hr', '5 hr', '6 hr', '8 hr']
            for i, tp in enumerate(time_points):
                if i < len(data['time_points']):
                    row[tp] = f"{data['time_points'][i]}%"
            writer.writerow(row)

def process_pdfs(input_dir, output_file):
    """Process all PDFs in input directory and generate CSV output"""
    # Create a temporary directory for CSV files
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Processing PDFs from: {input_dir}")
        print(f"Output will be saved to: {output_file}")
        
        # Process each PDF in the input directory
        csv_files = []
        for pdf_file in os.listdir(input_dir):
            if pdf_file.endswith('.pdf'):
                pdf_path = os.path.join(input_dir, pdf_file)
                # Convert PDF tables to CSV
                csv_files.extend(pdf_to_csv(pdf_path, temp_dir))
        
        # Process the CSV files and generate output
        if csv_files:
            process_csv_tables(csv_files, output_file)
            print(f"\nProcessing complete. Results saved to: {output_file}")
        else:
            print("\nNo PDF files found in input directory.")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Extract dissolution data from PDFs and save to CSV.")
    parser.add_argument("--input_dir", required=True, help="Directory containing input PDF files")
    parser.add_argument("--output_file", required=True, help="Path for output CSV file")
    
    args = parser.parse_args()
    
    # Convert paths to absolute paths
    input_dir = os.path.abspath(args.input_dir)
    output_file = os.path.abspath(args.output_file)
    
    # Check if input directory exists
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return
    
    # Process the PDFs
    process_pdfs(input_dir, output_file)

if __name__ == "__main__":
    main()
