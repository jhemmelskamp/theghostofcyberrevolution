import pandas as pd


eurepoc = pd.read_csv("eurepoc_processed.csv")
hiik = pd.read_csv("hiik_full_dyads.csv")
hiik_old = pd.read_csv("hiik_14_and_15_dyads.csv")

# Limit to incidents attributed to state actors
eurepoc = eurepoc[(eurepoc['initiator_category'] == 'State') | (eurepoc['initiator_category'] == 'State affiliated actor')]
eurepoc = eurepoc[eurepoc.start_date != "Not available"]

eurepoc.start_date = pd.to_datetime(eurepoc.start_date).dt.year
eurepoc = eurepoc.dropna()

# count incidents per dyad and year
eurepoc = eurepoc.groupby(["initiator_alpha_2", "receiver_alpha_2", "start_date"]).agg({"incident_id": "nunique", "weighted_intensity": "mean"}).reset_index()
eurepoc = eurepoc[eurepoc.start_date >= 2014]

# merge the two hiik datasets
hiik = pd.concat([hiik, hiik_old])

hiik.conflict = hiik.conflict.replace("na", 0)
hiik = hiik.drop_duplicates(subset=['state1', 'state2', 'year'])

# fill missing years
global_years = range(int(hiik['year'].min()), int(hiik['year'].max()) + 1)
hiik = hiik.set_index('year')
hiik = hiik.groupby(['state1', 'state2']).apply(lambda g: g.reindex(global_years)).reset_index(names=['state11', 'state22', 'year'])
hiik.rename(columns={'index': 'year'}, inplace=True)
hiik.intensity = hiik.intensity.fillna(0)


hiik = hiik[["state11", "state22", "year", "intensity"]]
eurepoc = eurepoc.rename({"initiator_alpha_2": "state1", "receiver_alpha_2": "state2", "start_date": "year"}, axis=1)
hiik = hiik.rename({"state11": "state1", "state22": "state2"}, axis=1)


main_data = hiik.merge(eurepoc, how="left", left_on=["state1", "state2", "year"], right_on=["state1", "state2", "year"])


internet_users = pd.read_csv("inet.csv")
internet_users['2021'] = internet_users['2020']
internet_users = internet_users.melt(id_vars=['Country Code'], value_vars=['2014', '2015', '2016', '2017', '2018', '2019', '2020', '2021'])
internet_users['variable']=internet_users['variable'].astype(int)
internet_users = internet_users.rename(columns={"variable": "year", "value": "inetrec"})

main_data = main_data.merge(internet_users, how="left", left_on=['state2', 'year'], right_on=['Country Code', 'year'])
internet_users = internet_users.rename(columns={"inetrec": "inetin"})
main_data = main_data.merge(internet_users, how="left", left_on=['state1', 'year'], right_on=['Country Code', 'year'])



# read and clean the prepared dataset on regime type and merge it
regime = pd.read_csv("regimes_processed.csv")
regime = regime[regime['Country/Territory'] != ""]
regime = regime.drop_duplicates(subset=['Country/Territory', 'Edition'])


main_data = main_data.merge(regime, how="left", left_on=['state1', 'year'], right_on=['Country/Territory', 'Edition'])
regime = regime.rename(columns={"Edition": "year"})

main_data = main_data.merge(regime, how="left", left_on=['state2', 'year'], right_on=['Country/Territory', 'year'], suffixes=("_in", "_rec"))


distance = pd.read_csv("dist.csv")
main_data = main_data.merge(distance, how="left", left_on=["state1", "state2"], right_on = ["iso_o", "iso_d"])

main_data.to_csv("final_dataset_3.csv", float_format='%.2f')