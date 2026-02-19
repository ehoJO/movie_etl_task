import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import pandas as pd

class BaseLoader(ABC):
    """
    Base class for all loaders.
    """
    @abstractmethod
    def load(self, *args, **kwargs) -> pd.DataFrame:
        pass

