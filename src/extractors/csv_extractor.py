from .base_extractor import BaseExtractor, timing
from typing import List, Dict, Any, Union
import pandas as pd


class CSVExtractor(BaseExtractor):
    def __init__(self, 
                path: str, 
                delimiter: str = ';'):
        self.path = path
        self.extension = ".csv"
        self.delimiter = delimiter


    @timing
    def extract(self, 
                output_format: str = "dataframe") -> Union[pd.DataFrame, List[Dict[str, Any]]]:
        """
        Wczytuje dane z pliku CSV.
        :param output_format: "dataframe" (domyślnie) lub "dict"
        """
        df = pd.read_csv(self.path, sep=self.delimiter, encoding='utf-8')

        if output_format == "dict":
            return df.to_dict(orient='records')
        
        return df
    
    @timing
    def print_tree(self, data):
        return self.columns
    
    def preview(self, data, n: int = 5):
        return data[:n]
