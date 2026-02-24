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
        
        # Если это regbook2026 и в финальной таблице уже есть данные
        if file_name == 'regbook2026' and not self.final_table.empty:
            # Находим общие регистрационные номера
            common_ids = set(df['Регистровый №']).intersection(set(self.final_table['Регистровый №']))
            
            if len(common_ids) > 0:
                # Создаем копию исходной таблицы для обновления
                temp_final = self.final_table.copy()
                
                for idx, row in df.iterrows():
                    reg_id = row['Регистровый №']
                    if idx % 200 == 0:
                        print(idx)
                    if reg_id in common_ids:
                        # Находим индекс строки в финальной таблице
                        final_idx = temp_final[temp_final['Регистровый №'] == reg_id].index[0]
                        
                        # Обновляем все столбцы кроме "Тип и назначение"
                        for col in df.columns:
                            if col != 'Тип и назначение':
                                temp_final.at[final_idx, col] = row[col]
                    else:
                        # Добавляем новую строку
                        temp_final = pd.concat([temp_final, pd.DataFrame([row])], ignore_index=True)
                
                self.final_table = temp_final
            else:
                # Если нет общих ID, просто добавляем все строки
                self.final_table = pd.concat([self.final_table, df], ignore_index=True)
        else:
            # Для всех остальных файлов или если финальная таблица пуста
            self.final_table = pd.concat([self.final_table, df], ignore_index=True)
            self.final_table = self.final_table.drop_duplicates(subset=['Регистровый №'], keep='first')

    def union(self):
        for table in self.excels_list.keys():
            self.add_rows_from_file(table)

    def save_table(self):
        self.final_table = self.final_table.drop(self.final_table.columns[self.col_len:], axis=1)
        self.final_table.to_excel(f"tables/river_reg_26.xlsx", index=False)

RT = River_table(excels_list)
RT.union()
RT.save_table()
column_number_map={}