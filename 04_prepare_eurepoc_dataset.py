import pandas as pd

# base is the eurepoc global dataset on cyber incidents v 1.3. dyads edition
df = pd.read_csv("eurepoc_dyads.csv")

df.initiator_alpha_2 = df.initiator_alpha_2.str.split(",")
df = df.explode("initiator_alpha_2")

import pycountry
def cc(row):
    try:
        return pycountry.countries.search_fuzzy(row)[0].alpha_3
    except:
        print(row)
    
df.initiator_alpha_2 = df.initiator_alpha_2.apply(cc)
df["receiver_alpha_2"] = df.receiver_country_alpha_2_code.apply(cc)

df = df[["incident_id", "start_date", "initiator_alpha_2", "receiver_alpha_2", "weighted_intensity", "initiator_category"]]

df.to_csv("eurepoc_processed.csv")