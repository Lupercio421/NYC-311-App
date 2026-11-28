def find_top_incidents(n=3):
    import pandas as pd
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    df =pd.read_csv(project_root / "resources" / "complaint.csv") # local path is resources/complaint.csv
    by_borough = df.groupby('Borough').count()[['UniqueKey']]
    cdf = by_borough.nlargest(n,'UniqueKey')[['UniqueKey']]
    return cdf

cdf=find_top_incidents()
pairs = [ (Borough,NumberofCalls) for Borough,NumberofCalls in zip(cdf.index,cdf['UniqueKey'])]



import folium
import requests
from folium import plugins
import pandas as pd
import matplotlib.pyplot as plt
from flask import request, redirect, render_template, url_for, Flask, jsonify
from sqlalchemy import create_engine
import os

sqlEngine = create_engine(os.environ["DATABASE_URL"])

dbConnection = sqlEngine.connect()

data311 = pd.read_sql("SELECT * FROM complaint", dbConnection)

pd.set_option('display.expand_frame_repr', False)


app = Flask(__name__)


@app.route("/",methods=["GET","POST"])
def home():
    m = folium.Map(location = [40.712776, -74.005974], zoom_start = 12)
    if request.method == "POST":
        zipcode = request.form.get("zipcode")
        df311 = data311[data311["Incident.Zip"].isin([zipcode])]
        for i in range(0,len(df311)):
            folium.Circle(
                location=[df311.iloc[i]["Latitude"], df311.iloc[i]["Longitude"]],
                popup="Date Closed: " + str(df311.iloc[i]["Closed.Date"]) + ". " + "<br>" "<br>" + "Complaint Type: " + df311.iloc[i]["Complaint.Type"]+ ". " + "<br>" "<br>" + "Agency: " + df311.iloc[i]["Agency.Name"],
                radius = 20,
                color = "#be535b",
                fill_color='dd0426',
            ).add_to(m)
    html_map = m._repr_html_()
    return render_template("homepage2.html", cmap=html_map, pairs = pairs)


if __name__ == "__main__":
    app.run(debug=True)


dbConnection.close()

