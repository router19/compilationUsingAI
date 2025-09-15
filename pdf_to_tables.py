import os
import pdfplumber
import csv

def pdf_to_csv(input_pdf, output_dir):
    """Convert tables from PDF to CSV files"""
    print(f"\nConverting {input_pdf} to CSV...")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Counter for table numbering
    table_count = 0
    
    with pdfplumber.open(input_pdf) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            # Extract tables from the page
            tables = page.extract_tables()
            
            for table_num, table in enumerate(tables, 1):
                if not table:  # Skip empty tables
                    continue
                    
                table_count += 1
                csv_filename = f"table_{page_num}_{table_num}.csv"
                csv_path = os.path.join(output_dir, csv_filename)
                
                print(f"Writing table {table_count} to {csv_filename}")
                
                # Write table to CSV
                with open(csv_path, 'w', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    for row in table:
                        # Clean the row data
                        cleaned_row = [str(cell).strip() if cell else '' for cell in row]
                        writer.writerow(cleaned_row)
    
    return table_count

def main():
    # Create temporary directory for CSV files
    temp_dir = "temp_tables"
    
    # Process each PDF in the input directory
    input_dir = "input"
    for pdf_file in os.listdir(input_dir):
        if pdf_file.endswith('.pdf'):
            pdf_path = os.path.join(input_dir, pdf_file)
            num_tables = pdf_to_csv(pdf_path, temp_dir)
            print(f"\nExtracted {num_tables} tables from {pdf_file}")

if __name__ == "__main__":
    main()
