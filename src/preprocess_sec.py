import pandas as pd

# Load the large text files
print("Reading SEC text files... this might take a minute.")
sub = pd.read_csv('sub.txt', sep='\t')
num = pd.read_csv('num.txt', sep='\t')

# Save as Parquet
sub.to_parquet('submissions.parquet')
num.to_parquet('numbers.parquet')

print("Success! Files converted to Parquet for high-speed analysis.")