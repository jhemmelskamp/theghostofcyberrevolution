clear all
import delimited "final_dataset_3.csv", numericcols(5)

gen dyad = state1 + " - " + state2
egen dyad_id = group(dyad)
rename incident_id cyber

//remove possible duplicates
duplicates drop dyad_id year, force
drop if year > 2021
// preparing panel data structure
xtset dyad_id year

gen intensity_t1 = L.intensity

// prepare dataset, generate dummy variables
gen cyber_raw = cyber
replace cyber = 0 if cyber == .
replace cyber = 1 if cyber > 1
gen cyber_t1 = L.cyber

replace intensity = 0 if intensity < 0
replace intensity = 0 if intensity == .

replace cyber_t1 = 0 if cyber_t1 == .
replace cyber_t1 = 1 if cyber_t1 > 1

replace intensity_t1 = 0 if intensity_t1 < 0
replace intensity_t1 = 0 if intensity_t1 == .

generate vio = .
replace vio = 1 if intensity > 2
replace vio = 0 if intensity <= 2

generate vio_t1 = .
replace vio_t1 = 1 if intensity_t1 > 2
replace vio_t1 = 0 if intensity_t1 <= 2

// log inetusers
gen login = log(inetin)
gen login2 = log(inetrec)

//log, sc inetusers
egen user_in = std(login)
egen user_rec = std(login2)


// inverse standardized distance between capitals
egen distance = std(1/distcap)

// nuclear weapons states receivers
gen nuclear = 0
replace nuclear = 1 if state2 == "USA" |  state2 == "RUS" | state2 == "CHN" | state2 == "IDN" | state2 == "GBR" | state2 == "FRA" | state2 == "PAK" | state2 == "PRK" | state2 == "ISR"

// nuclear weapons states initiators
gen nuclear_in = 0
replace nuclear_in = 1 if state1 == "USA" |  state1 == "RUS" | state1 == "CHN" | state1 == "IDN" | state1 == "GBR" | state1 == "FRA" | state1 == "PAK" | state1 == "PRK" | state1 == "ISR"


// Regressions XOR Conflicts
generate xor_cyber = 0
replace xor_cyber = 1 if cyber == 1 & vio == 0

//melogit xor_cyber il.cyber il.vio||dyad_id:, or

melogit xor_cyber il.cyber il.vio user_in user_rec||dyad_id:, or

melogit xor_cyber il.cyber il.vio user_in user_rec ib1.status_in ib1.status_rec||dyad_id:, or

melogit xor_cyber il.cyber il.vio user_in user_rec ib1.status_in ib1.status_rec distance||dyad_id:, or

melogit xor_cyber il.cyber il.vio user_in user_rec ib1.status_in ib1.status_rec i.contig i.nuclear i.nuclear_in ||dyad_id:, or


// XOR Conventional
generate xor_conv = 0
replace xor_conv = 1 if cyber == 0 & vio == 1

melogit xor_conv il.cyber il.vio||dyad_id:, or

melogit xor_conv il.cyber il.vio user_in user_re||dyad_id:, or

melogit xor_conv il.cyber il.vio user_in user_re ib1.status_in ib1.status_rec||dyad_id:, or

melogit xor_conv il.cyber il.vio user_in user_re ib1.status_in ib1.status_rec distance||dyad_id:, or

melogit xor_conv il.cyber il.vio user_in user_re ib1.status_in ib1.status_rec i.contig i.nuclear i.nuclear_in||dyad_id:, or

//melogit xor_conv il.cyber user_in user_re ib1.status_in ib1.status_rec i.contig i.nuclear i.nuclear_in i.territory||dyad_id:, or



// AND
generate both = 0
replace both = 1 if cyber == 1 & vio == 1

melogit both il.cyber il.vio||dyad_id:, or

melogit both il.cyber il.vio user_in user_re||dyad_id:, or

melogit both il.cyber il.vio user_in user_re ib1.status_in ib1.status_rec||dyad_id:, or

melogit both user_in user_re ib1.status_in ib1.status_rec distance||dyad_id:, or

melogit both il.xor_conv il.xor_cyber il.both user_in user_re ib1.status_in ib1.status_rec i.contig i.nuclear i.nuclear_in||dyad_id:, or

//melogit both il.xor_conv il.xor_cyber il.both user_in user_re ib1.status_in ib1.status_rec i.contig i.nuclear i.nuclear_in i.system_ideology || dyad_id:, or

