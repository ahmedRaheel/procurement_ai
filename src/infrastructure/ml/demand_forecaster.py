import numpy as np
from sklearn.linear_model import LinearRegression


class LinearDemandForecaster:
     def __init__(self):
        sales = np.array([
            10, 12, 14, 16, 18, 20
        ])
        days = np.arange(
            1,
            len(sales) + 1
        ).reshape(-1, 1)
        self.model = LinearRegression()
        self.model.fit(days, sales)
        self.last_day = len(sales)

     def predict(
        self,
        product: str,
        days: int
    ) -> int:
        if product != "laptop":
            raise ValueError("Model unavailable")
        if not 1 <= days <= 30:
            raise ValueError("Invalid forecast horizon")
        future = np.arange(
            self.last_day + 1,
            self.last_day + days + 1
        ).reshape(-1, 1)
        forecast = self.model.predict(future)
        return sum(
            max(0, round(float(value)))
            for value in forecast
        )
