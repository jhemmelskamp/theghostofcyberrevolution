import pandas as pd;
import re
import pycountry


"""
This file prepares HIIK datasets for 2014 and 2015 for analysis and appends it to the concurrent dataset for 2016-2023.
HIIK does not offer a combined datset for 2014-2023, so we need to merge the datasets manually.
"""


def validate_country(row):
    return pycountry.countries.search_fuzzy(row)[0].alpha_3


hiik = pd.read_csv("hiik15.csv")

hiik = hiik[hiik["type"] == "interstate"] # limit observations to interstate conflict


"""
Data cleaning
"""

# fix a hiik coding errors
hiik['conflict'] = hiik.conflict.str.replace(r"\(.*\)","", regex=True) # remove regions in parantheses because they do not matter for this research
hiik['conflict'] = hiik.conflict.str.replace("UAE","ARE", regex=True) # HIIK uses UAE instead of alpha3 code ARE
hiik['conflict'] = hiik.conflict.str.replace("KosovoÂ°","Kosovo", regex=True) # fixing a typo whenever Kosovo is part of a conflict
hiik['conflict'] = hiik.conflict.str.replace(r"( et. al)","", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace(r"( et al.)","", regex=True) # remove unspecified allies in another format
hiik['conflict'] = hiik.conflict.str.replace("DR Congo","Congo", regex=True) # remove unspecified allies in another format
hiik['conflict'] = hiik.conflict.str.replace("FYROM","MKD", regex=True) # remove unspecified allies in another format
hiik['conflict'] = hiik.conflict.str.replace("DR Congo","congo", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("Syria  Türkiye","Syria – Türkiye", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("Turkey","Türkiye", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("State of Palestine°","Palestine", regex=True) # remove unspecified allies
hiik['conflict'] = hiik.conflict.str.replace("State of PalestineÂ°","Palestine", regex=True) # remove unspecified allies

# fill NA values
hiik = hiik.fillna('na')


"""
Generating a dyadic dataset. The conflict name always contains both sides. They need to be split into two columns. Sometimes, multiple states are involved.
The code will split them and handle them as individual conflict dyads.
"""
# fix hiik seperator errors
hiik.conflict = hiik.conflict.replace("-", "–", regex=True) 
hiik.conflict = hiik.conflict.replace("â€“", "–", regex=True) 

# Split into two column
hiik[["state1", "state2"]] = hiik.conflict.str.split("–", expand=True)[[0,1]]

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
            rows_list.append(copy_row)  # Append the Series directly

hiik2 = pd.DataFrame(rows_list)  # Create DataFrame from list of Series objects

hiik2["state1"] = hiik2.state1.str.strip()
hiik2["state2"] = hiik2.state2.str.strip()


# Using Alpha3 codes for countries, pycountry is used to look up the codes
print("Looking up alpha3 codes. This will take a while.")
hiik2["state1"] = hiik2['state1'].apply(validate_country)
hiik2["state2"] = hiik2['state2'].apply(validate_country)
hiik2 = hiik2.rename(columns={"intensity2014": 2014, "intensity2015": 2015})
hiik2 = hiik2.melt(id_vars=['state1', 'state2'], value_vars=[2014, 2015], var_name="year", value_name="intensity")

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
hiik2.to_csv("hiik_14_and_15_dyads.csv", index=False)
