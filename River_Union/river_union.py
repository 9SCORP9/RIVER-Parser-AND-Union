import json

import pandas as pd

excels_list_name = 'excels_list'
with open(f'texts/{excels_list_name}.json', 'r', encoding='utf-8') as file:
    excels_list=json.load(file)
#print(excels_list)
print('============')

def get_col_map():
    file_name='stolbtsy_v_faylakh'
    df=pd.read_excel(f"tables/{file_name}.xlsx", header=None)
    pre_result_dict={row[0]: list(set(row[1:].tolist())) for _, row in df.iloc[1:].iterrows()}
    result_dict = {}
    col_len = len(df.iloc[1:, 0])
    for key, value in pre_result_dict.items():
        for val in value:
            result_dict[val]=key

    result_table=pd.DataFrame(columns=df.iloc[1:, 0])

    return result_dict, result_table, col_len


class River_table:
    def __init__(self, excels_list):
        self.excels_list=excels_list
        self.col_map, self.final_table, self.col_len=get_col_map()


    def add_rows_from_file(self, file_name):
        print(file_name)
        df=pd.read_excel(f"tables/{file_name}.xlsx", header=self.excels_list[file_name]-1)
        df=df.rename(columns=self.col_map)
        #print(df.columns)
        self.final_table=pd.concat([self.final_table, df], ignore_index=True)
        self.final_table=self.final_table.drop_duplicates(subset=['Регистровый №'], keep='first')

    def union(self):
        for table in self.excels_list.keys():
            self.add_rows_from_file(table)


    def save_table(self):
        self.final_table = self.final_table.drop(self.final_table.columns[self.col_len:], axis=1)
        self.final_table.to_excel(f"tables/river_reg.xlsx", index=False)

#print(col_map)
#print(final_table)
RT = River_table(excels_list)
RT.union()
RT.save_table()
column_number_map={}

