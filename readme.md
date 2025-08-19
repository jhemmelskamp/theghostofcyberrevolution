
## Data for reproduction

#### Software required
1. Stata 17.0 + 
2. Python 3.10.11
3. Pandas 1.4.4

#### Usage

For simple reproduction, the easiest way would be to use final_dataset_3.csv in the Stata working directory and execute stata_analysis.do. or full reproduction, Python and Pandas have to be installed before. Run in the order 1-5.

| Filename                        | Description                                                                                                                                                                                                                                  |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 01_merge_old_hiik_dataset.py    | This file prepares HIIK datasets for 2014 and 2015 for analysis and appends it to the concurrent dataset for 2016-2023.<br><br>HIIK does not offer a combined datset for 2014-2023, so we need to merge the datasets manually.               |
| 02_prepare_hiik.py              | This file prepares the HIIK dataset for further analysis. It extracts the dyads from the conflict column and converts them to alpha3 codes.<br><br>Note: if you download the clean dataset, please remove the first row before running this. |
| 03_prepare_worldbank_dataset.py | This file prepares the worldbank dataset for analysis, in particular by bringing it into a long format.                                                                                                                                      |
| 04_prepare_eurepoc_dataset.py   | This file takes the EuRepoC dyadic dataset and prepares it for analysis, in particular by adding ALPHA-2 codes.                                                                                                                              |
| 05_generate_full_dataset.py     | This file combines and cleans all the data before creating the final dataset for analysis.                                                                                                                                                   |
| stata_analysis.do               | This is the analysis for the paper. Analysis uses final_dataset_3.csv and runs in stata.                                                                                                                                                     |
|                                 |                                                                                                                                                                                                                                              |
