from src.loaders.base_loader import BaseLoader
import os

class CSVLoader(BaseLoader):
    def __init__(self, 
                 output_dir: str = "data/output"):
        self.output_dir = output_dir

        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def load(self, 
             data_dict: dict):
        """
        Przyjmuje słownik DataFrame'ów i zapisuje każdy jako osobny plik CSV.
        """
        for table_name, df in data_dict.items():
            file_path = os.path.join(self.output_dir, f"{table_name}.csv")
            df.to_csv(file_path, index=False)
