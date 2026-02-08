import tarfile
import gzip
import os

# Path to your downloaded file
archive_path = r'C:\Users\Asus\Downloads\diabetes\diabetes-data.tar.Z'
extract_to = r'C:\Users\Asus\OneDrive\Desktop\SE\glycofriend\diabetes_data'

print("Starting extraction process...")
print(f"Looking for file: {archive_path}")

# Check if file exists
if not os.path.exists(archive_path):
    print(f"ERROR: File not found at {archive_path}")
    print("\nPlease check:")
    print("1. Is the file in your Downloads folder?")
    print("2. Is it named exactly 'diabetes-data.tar.Z'?")
    exit()

print("✓ File found!")

try:
    print("\nStep 1: Decompressing .Z file...")
    
    # .tar.Z is actually a gzip-compressed tar file
    with gzip.open(archive_path, 'rb') as f_in:
        tar_path = archive_path.replace('.tar.Z', '.tar')
        with open(tar_path, 'wb') as f_out:
            f_out.write(f_in.read())
    
    print("✓ Decompressed .Z file")
    
    print("\nStep 2: Extracting tar archive...")
    
    # Create extraction directory if it doesn't exist
    os.makedirs(extract_to, exist_ok=True)
    
    # Extract the tar archive
    with tarfile.open(tar_path, 'r') as tar:
        tar.extractall(path=extract_to)
    
    print(f"✓ Extracted all files to: {extract_to}")
    
    # Clean up the intermediate .tar file
    os.remove(tar_path)
    print("✓ Cleanup complete!")
    
    # List what we got
    print("\nExtracted files:")
    file_count = 0
    for root, dirs, files in os.walk(extract_to):
        for file in files:
            file_count += 1
            if file_count <= 10:  # Show first 10 files
                print(f"  - {file}")
    
    print(f"\nTotal files extracted: {file_count}")
    
except gzip.BadGzipFile:
    print("\nERROR: This doesn't appear to be a valid .Z (gzip) file.")
    print("The file might be corrupted or in a different format.")
    print("\nTry using 7-Zip to extract it manually instead.")
    
except Exception as e:
    print(f"\nERROR occurred: {type(e).__name__}")
    print(f"Details: {str(e)}")
    print("\nTry using 7-Zip to extract the file manually.")

print("\nDone!")