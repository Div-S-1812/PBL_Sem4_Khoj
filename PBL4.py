#import matplotlib.pyplot as plt 
import pandas as pd
import geopandas as gpd
import streamlit as st
import pydeck as pdk
from serpapi.google_search import GoogleSearch
import os 
from dotenv import load_dotenv
load_dotenv()

st.markdown('<h1 style="color:#4285f4;">KHOJ</h1>', unsafe_allow_html=True)
st.subheader("_Google Search Trends Data Visualizer_")
api_key = os.getenv("api_key") 

#st.write(st.__version__)
#the function retrieving the data from serpapi 
searchParameters={
    "engine": "google_trends", 
    "num": "10", 
    "api_key": api_key
}

query = st.text_input("Search Query")

def searchResults(data_type: str, query:str):
    searchParameters['data_type']= data_type
    searchParameters['q']=query

    search=GoogleSearch(searchParameters)
    results=search.get_dict()
    if "error" in results:
        print("API Error Message: ", results['error'])
        # Common messages: "Invalid API key", "Missing query", etc.
    else:
        return results

#retrieving time series data
def plotTimeseries():
    dates=[]
    extrctdVal=[]
    timeseries=searchResults('TIMESERIES', query) 
    for i in timeseries['interest_over_time']['timeline_data']:
        dates.append(i['date'])
        for j in i['values']:
            extrctdVal.append(j['extracted_value'])
    
    df=pd.DataFrame(extrctdVal, dates)
    
    st.line_chart(df, color="#ff4b4b")

if query!="":
    plotTimeseries()

#retrieving geographic data 
def plotGeoMap0():
    country=[]
    extrctdVal=[]

    geoMap_0=searchResults('GEO_MAP_0', query) 
    for i in geoMap_0['interest_by_region']:
        country.append(i['location'])
        extrctdVal.append(i['extracted_value'])

    df=gpd.GeoDataFrame(extrctdVal, country)
    #df.style.background_gradient(cmap='Blues')
    df.plot(color="#4285f4")

if query!="":
    plotGeoMap0()

#retrieving geographic comparison for related queries
def plotGeographicInterestByRegion():
    topics=[]
    relatedQueries=searchResults('RELATED_QUERIES', query)

    for j in relatedQueries['related_queries']['top'][0:3]:
        topics.append(j['query'])

    #print(topics) 

    strQuery = ", ".join(topics)
    #print(strQuery)
    
    geo_map=searchResults('GEO_MAP', strQuery)

    dataList=[]
    totalDataList=[]
    for i in geo_map['compared_breakdown_by_region']:
        dataList.append(i['location'])
        for j in i['values']:
            dataList.append(j['extracted_value'])
        totalDataList.append(dataList)
        dataList=[]

    
    #print(totalDataList)
    cols = ["Regions"] + topics

    df=pd.DataFrame(totalDataList, columns=cols)
    #print(df)
    
    df.set_index("Regions", inplace=True)
    st.bar_chart(df, stack=False, width=5555750, color=["#ff4b4b","#fbbc05","#673ab7"])

if query!="":
    plotGeographicInterestByRegion()

nTopics=st.slider("How many topics would you like to view?", 0, 15, key="topics")
#displaying top topics and rising topics 
def plotRelatedTopics(opt, nTopics): 
    #extrctdVal=[] 

    relatedTopics=searchResults('RELATED_TOPICS', query)
    #type=int(input("Do you want to search the topmost related topics or rising related topics? \n 1 for topmost related topics \n2 for rising related topics: "))

    
    if opt=="Top Topics":
       st.subheader("Top Topics: ")
             
       for i in relatedTopics['related_topics']['top'][:nTopics]:
            st.write(i['topic']['title'])
                
    elif opt=="Rising Topics":
        st.subheader("Related Topics: ")
        for i in relatedTopics['related_topics']['rising'][:nTopics]:
            st.write(i['topic']['title'])
        
opt1=st.selectbox("Would you like to see top topics or rising topics?", ("Top Topics", "Rising Topics"))
if query!="":
    plotRelatedTopics(opt1, nTopics)

nQueries=st.slider("How many topics would you like to view?", 0, 15, key="queries")

# retrieving related queries (rising and top to the user)
def plotRelatedQueries(opt, nQueries): 
    queriesTop=[]
    queriesRising=[]
    #extrctdVal=[] 

    relatedQueries=searchResults('RELATED_QUERIES', query)
    #type=int(input("Do you want to search the topmost related queries or rising related queries? \n 1 for topmost related queries \n2 for rising related queries: "))

    if opt=="Rising Queries":
        st.subheader("Rising Queries: ")
        for i in relatedQueries['related_queries']['top'][:nQueries]:
            st.write(i['query'])
        #extrctdVal.append(i['extracted_value'])

    elif opt=="Top Queries":
        st.subheader("Top Queries: ")
        for i in relatedQueries['related_queries']['rising'][:nQueries]:
            st.write(i['query'])
        #extrctdVal.append(i['extracted_value'])

opt2=st.selectbox("Would you like to see rising queries or top queries?", ("Rising Queries", "Top Queries"))
if query!="":
    plotRelatedQueries(opt2, nQueries)