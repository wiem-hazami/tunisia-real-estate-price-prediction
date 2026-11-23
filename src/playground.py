import pandas as pd

df = pd.read_csv("data/raw/listings.csv")

#rint(df.shape)
#int(df["sub_category"].value_counts())
#rint(df["price"].describe())

#rint(df[df["price"] == 0][["title", "price"]])

code = "60be84bd50ab95b45b08a09e"
print(df[df["sub_category"] == code][["title", "price"]])