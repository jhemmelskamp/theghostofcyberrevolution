import pandas as pd;
import re
import pycountry

"""
This file prepares the HIIK dataset for further analysis. It extracts the dyads from the conflict column and converts them to alpha3 codes.
Note: if you download the clean dataset, please remove the first row before running this.
"""

def validate_country(row):
    return pycountry.countries.search_fuzzy(row)[0].alpha_3

# files have to be manually converted to international csv format because they come in german format
hiik = pd.read_csv("hiik_2023.csv", sep=";")
hiik2 = pd.DataFrame()

hiik = hiik[hiik["type"] == "interstate"] # limit observations to interstate conflict
hiik['conflict'] = hiik.conflict.str.replace(r"\(.*\)","", regex=True) # remove regions in parantheses because they do not matter for this research
hiik['conflict'] = hiik.conflict.str.replace("UAE","ARE", regex=True) # HIIK uses UAE instead of alpha3 code ARE
hiik['conflict'] = hiik.conflict.str.replace("KosovoÂ°","Kosovo", regex=True) # fixing Kosovo name
hiik['conflict'] = hiik.conflict.str.replace("Kosovo°","Kosovo", regex=True) # fixing Kosovo name
hiik['conflict'] = hiik.conflict.str.replace(r"( et. al)","", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace(r"( et al.)","", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("DR Congo","congo", regex=True) # remove unspecified allies

# fix a hiik coding error
hiik['conflict'] = hiik.conflict.str.replace("Syria  Türkiye","Syria – Türkiye", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("Turkey","Türkiye", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("State of Palestine°","Palestine", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("State of PalestineÂ°","Palestine", regex=True) # remove unspecified allies


"""
HIIK uses three different delimiters: -, –, and â€“. We need to replace them with the correct one.
"""

hiik.conflict = hiik.conflict.replace("-", "–", regex=True) # hiik suffers from encoding errors
hiik.conflict = hiik.conflict.replace("â€“", "–", regex=True) # hiik suffers from encoding errors
hiik[["state1", "state2"]] = hiik.conflict.str.split("–", expand=True)[[0,1]]


# the dataset for 2023 has a lot of empty columns, we need to remove them
hiik = hiik.dropna(axis=1, how='all')

hiik = hiik.fillna('na')
hiik.to_csv("test.csv")
hiik2 = pd.DataFrame()

rows_list = []

for index, row in hiik.iterrows():
    # Split state1 and state2 into lists, even if there's only one value.
    states1 = row['state1'].split(", ") if "," in row['state1'] else [row['state1']]
    states2 = row['state2'].split(", ") if "," in row['state2'] else [row['state2']]
    
    # Create a new row for each combination of state1 and state2
    for s1 in states1:
        for s2 in states2:
            copy_row = row.copy(deep=True)
            copy_row['state1'] = s1
            copy_row['state2'] = s2
            rows_list.append(copy_row.to_frame().T)

# Concatenate all rows once at the end
hiik2 = pd.concat(rows_list, ignore_index=True)

hiik2["state1"] = hiik2.state1.str.strip()
hiik2["state2"] = hiik2.state2.str.strip()

print("Looking up alpha3 codes. This will take a while.")
hiik2["state1"] = hiik2['state1'].apply(validate_country)
hiik2["state2"] = hiik2['state2'].apply(validate_country)

# To create reverse pairs, add this after the current pairing loop:
rows_list_reverse = []

for index, row in hiik2.iterrows():
    copy_row = row.copy(deep=True)
    # Swap state1 and state2
    temp_state = copy_row['state1']
    copy_row['state1'] = copy_row['state2']
    copy_row['state2'] = temp_state
    rows_list_reverse.append(copy_row)

# First create a DataFrame from rows_list_reverse, then concatenate
reversed_df = pd.DataFrame(rows_list_reverse)

# Ensure the column order matches
reversed_df = reversed_df[hiik2.columns]

# Add reverse pairs to the dataset
hiik2 = pd.concat([hiik2, reversed_df], ignore_index=True)

# Clean any potential NaN values and save without index
hiik2 = hiik2.fillna('')

hiik2.to_csv("hiik_full_dyads.csv")