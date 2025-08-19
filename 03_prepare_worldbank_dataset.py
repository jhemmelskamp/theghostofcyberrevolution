import pandas as pd;

regime = pd.read_csv("alpha_3_and_regimetype.csv")
regime = regime[regime['Country/Territory'] != ""]
regime = regime.drop_duplicates(subset=['Country/Territory', 'Edition'])

inet = pd.read_csv("inet.csv")

inet['2021'] = inet['2020']
inet = inet.melt(id_vars=['Country Code'], value_vars=['2000', '2001', '2002','2003','2004','2005','2006','2007','2008','2009','2010', '2011', '2012', '2013', '2014', '2015', '2016', '2017', '2018', '2019', '2020', '2021'])
inet['variable']=inet['variable'].astype(int)


regime = regime.merge(inet, how="left", left_on=['Country/Territory', 'Edition'], right_on=['Country Code', 'variable'])

regime.to_csv("regimes_processed.csv")