import os
import csv

def process_csv_tables(csv_dir, output_csv):
    """Process CSV tables to extract dissolution data"""
    # Store batch data
    batch_data = {}
    
    # Process each CSV file
    for filename in sorted(os.listdir(csv_dir)):
        if not filename.endswith('.csv'):
            continue
            
        filepath = os.path.join(csv_dir, filename)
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
                    
                    elif in_dissolution_section:
                        if "Mean" in first_cell:
                            # The mean row contains the values we want
                            mean_values = [cell.strip() for cell in row[1:10]]  # Get first 9 values
                            print(f"Found mean values: {mean_values}")
                        elif "Min" in first_cell:
                            min_values = [cell.strip() for cell in row[1:10]]
                            print(f"Found min values: {min_values}")
                        elif "Max" in first_cell:
                            max_values = [cell.strip() for cell in row[1:10]]
                            print(f"Found max values: {max_values}")
                            
                            # After finding all values (Mean, Min, Max), store the data
                            if batch_number and mean_values and min_values and max_values:
                                # Create base data dictionary
                                base_data = {
                                    'Name of Project': 'Tofacitinib ER Tablets',
                                    'Claim/Strength (mg/tablet)': strength or "11 mg/Tablet",
                                    'Batch Number': batch_number,
                                    'Media': 'pH6.80 Phosphate buffer',
                                    'Volume of Medium': '900',
                                    'Apparatus': 'Apparatus USP-II',
                                    'Rotational speed': '50'
                                }
                                
                                # Create three entries for Mean, Min, and Max
                                suffixes = [' (Mean)', ' (Min)', ' (Max)']
                                value_sets = [mean_values, min_values, max_values]
                                
                                for suffix, values in zip(suffixes, value_sets):
                                    data = base_data.copy()
                                    data['Data Type'] = suffix.strip('() ')
                                    data['time_points'] = values
                                    key = f"{batch_number}{suffix}"
                                    batch_data[key] = data
                                
                                # Reset flags and values
                                in_dissolution_section = False
                                mean_values = None
                                min_values = None
                                max_values = None
    
    # Write to output CSV
    with open(output_csv, 'w', newline='') as f:
        # Define headers
        headers = ['Name of Project', 'Claim/Strength (mg/tablet)', 'Batch Number', 
                  'Media', 'Volume of Medium', 'Apparatus', 'Rotational speed',
                  'Data Type',
                  '1 hr', '1.5 hr', '2 hr', '2.5 hr', '3 hr', '4 hr', '5 hr', '6 hr', '8 hr']
        
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        
        # Sort the data by batch number and then by data type (Mean first, then Min, then Max)
        sorted_keys = sorted(batch_data.keys(), 
                           key=lambda x: (x.split(' (')[0], 
                                        {'Mean': 0, 'Min': 1, 'Max': 2}.get(batch_data[x]['Data Type'], 3)))
        
        # Write data
        for key in sorted_keys:
            data = batch_data[key]
            row = {k: data[k] for k in headers if k in data}
            # Add time points
            time_points = ['1 hr', '1.5 hr', '2 hr', '2.5 hr', '3 hr', '4 hr', '5 hr', '6 hr', '8 hr']
            for i, tp in enumerate(time_points):
                if i < len(data['time_points']):
                    row[tp] = f"{data['time_points'][i]}%"
            writer.writerow(row)

def main():
    csv_dir = "temp_tables"
    output_csv = "output/compilation2.csv"
    process_csv_tables(csv_dir, output_csv)

if __name__ == "__main__":
    main()
