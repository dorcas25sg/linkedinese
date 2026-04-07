#!/usr/bin/env python3
"""
Import mundane statements into DynamoDB from JSON file
Usage: python3 import_statements.py sample-statements.json
"""

import json
import sys
import boto3
from botocore.exceptions import ClientError

def load_json_file(filename):
    """Load the JSON file with statements"""
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: '{filename}' is not valid JSON")
        sys.exit(1)

def batch_write_items(table_name, items, region='us-east-1'):
    """Write items to DynamoDB in batches of 25"""
    dynamodb = boto3.resource('dynamodb', region_name=region)
    table = dynamodb.Table(table_name)
    
    total_items = len(items)
    print(f"Importing {total_items} items into {table_name}...")
    
    # DynamoDB batch_write can handle max 25 items at a time
    batch_size = 25
    success_count = 0
    
    for i in range(0, total_items, batch_size):
        batch = items[i:i + batch_size]
        
        try:
            with table.batch_writer() as writer:
                for item in batch:
                    # Ensure the item has a Statement field
                    if 'Statement' not in item:
                        print(f"Warning: Item missing 'Statement' field: {item}")
                        continue
                    
                    writer.put_item(Item=item)
                    success_count += 1
            
            print(f"Progress: {min(i + batch_size, total_items)}/{total_items} items imported")
            
        except ClientError as e:
            print(f"Error writing batch: {e}")
            print(f"Failed batch: {batch}")
    
    print(f"\n✅ Successfully imported {success_count}/{total_items} items")
    return success_count

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 import_statements.py <json_file>")
        print("\nExample:")
        print("  python3 import_statements.py sample-statements.json")
        print("\nExpected JSON format:")
        print('  [')
        print('    {"Statement": "I made coffee this morning"},')
        print('    {"Statement": "I was late to a meeting"}')
        print('  ]')
        sys.exit(1)
    
    json_file = sys.argv[1]
    table_name = 'LinkedInese-MundaneStatements'
    
    # Load data
    print(f"Loading data from: {json_file}")
    items = load_json_file(json_file)
    
    if not isinstance(items, list):
        print("Error: JSON file must contain an array of objects")
        sys.exit(1)
    
    print(f"Found {len(items)} items to import")
    
    # Confirm before proceeding
    response = input(f"\nImport {len(items)} items into table '{table_name}'? (y/N): ")
    if response.lower() != 'y':
        print("Import cancelled")
        sys.exit(0)
    
    # Import the data
    batch_write_items(table_name, items)
    
    print("\n✅ Import complete!")
    print(f"\nVerify the import:")
    print(f"  aws dynamodb scan --table-name {table_name} --select COUNT")

if __name__ == '__main__':
    main()
