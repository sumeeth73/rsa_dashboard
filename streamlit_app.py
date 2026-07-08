import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Set page configuration to wide layout
st.set_page_config(layout="wide", page_title="Sales Dashboard")
st.header("🍔 Restaurant Sales Analysis")

#Loading CSV Data
df = pd.read_csv("rest_sales.csv")

df['sales_amount'] = pd.to_numeric(df['sales_amount'], errors='coerce')
df['customer_rating'] = pd.to_numeric(df['customer_rating'], errors='coerce')
df['qty'] = pd.to_numeric(df['qty'], errors='coerce')
    
#Sidebar Filters
#st.sidebar.header("FILTER")
   
# Unique options for multiselects
branches = sorted(df['branch'].dropna().unique())
months = sorted(df['Month'].dropna().unique())
cuisines = sorted(df['cuisine'].dropna().unique())
items = sorted(df['Item_name'].dropna().unique())
    
# Multiselect filters
selected_branches = st.sidebar.multiselect("Select Branch", options=branches, default=branches)
selected_months = st.sidebar.multiselect("Select Month", options=months, default=months)
selected_cuisines = st.sidebar.multiselect("Select Cuisine", options=cuisines, default=cuisines)
selected_items = st.sidebar.multiselect("Select Item", options=items, default=items)
st.sidebar.markdown("--")
st.sidebar.text("Designed By - Sumeet Prabhakaran") 

# Filter the DataFrame based on user selection
filtered_df = df[
      (df['branch'].isin(selected_branches)) &
      (df['Month'].isin(selected_months)) &
      (df['cuisine'].isin(selected_cuisines)) &
      (df['Item_name'].isin(selected_items))
    ]
    
# Check if filtered data is empty to prevent crashes
if filtered_df.empty:
   st.warning("No data available for the selected filters.")
else:
   #ROW 1: Key Performance Indicators (KPI Metrics) 
   total_amount = filtered_df['sales_amount'].sum()
   total_cuisines = filtered_df['cuisine'].nunique()
   total_ratings_count = filtered_df['customer_rating'].count()
   avg_sales = filtered_df['sales_amount'].mean()
   avg_rating = filtered_df['customer_rating'].mean()

   kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
   kpi1.metric("Total Amount", f"${total_amount:,.2f}",border=2)
   kpi2.metric("Total Cuisines", f"{total_cuisines}",border=2)
   kpi3.metric("Total Ratings Count", f"{total_ratings_count}",border=2)
   kpi4.metric("Avg Sales / Order", f"${avg_sales:,.2f}",border=2)
   kpi5.metric("Avg Rating", f"{avg_rating:.2f} ⭐",border=2)
        
   #st.markdown("---")
        
   #ROW 2: Charts (Monthly Sales, Branch Sales, Cuisine vs Ratings)
   row2_col1, row2_col2, row2_col3 = st.columns(3, gap="small", vertical_alignment="top") 
       
   with row2_col1:
        with st.container(height=250, border=True, key="ms"):            
             # Group by Month; you can sort this if your month formats allow
             monthly_sales = filtered_df.groupby('Month')['sales_amount'].sum().reset_index()
             fig_monthly = px.bar(monthly_sales, title="Monthly Sales", x='Month', y='sales_amount', 
                                 labels={'sales_amount': 'Sales Amount'},
                                 color_discrete_sequence=["#5e3608"])
             st.plotly_chart(fig_monthly, use_container_width=True,width=400, height=250)
            
   with row2_col2:
        with st.container(height=250, border=True, key="bs"):
             #st.subheader("Branch Sales")
             branch_sales = filtered_df.groupby('branch')['sales_amount'].sum().reset_index()
             fig_branch = px.pie(branch_sales, title="Branch Sales", values='sales_amount', names='branch', hole=0.5)
             st.plotly_chart(fig_branch, use_container_width=True,width=400, height=250)
            
   with row2_col3:
        with st.container(height=250, border=True, key="cc"):
             #st.subheader("Cuisine: Order Count vs Avg Rating")
             # Grouping for secondary axis chart
             cuisine_metrics = filtered_df.groupby('cuisine').agg(
                order_count=('order_id', 'count'),
                avg_rating=('customer_rating', 'mean')
              ).reset_index()
            
              # Create subplots with a secondary y-axis
             fig_cuisine_combo = make_subplots(specs=[[{"secondary_y": True}]])
            
              # Add Bar for Order Count
             fig_cuisine_combo.add_trace(
             go.Bar(x=cuisine_metrics['cuisine'], y=cuisine_metrics['order_count'], 
                       name="Order Count", marker_color='rgba(158,202,225,0.8)'),
                secondary_y=False
               )
               # Add Line for Average Rating
             fig_cuisine_combo.add_trace(
              go.Scatter(x=cuisine_metrics['cuisine'], y=cuisine_metrics['avg_rating'], 
                           name="Avg Rating", mode='lines+markers', marker_color='red'),
                secondary_y=True
               )
            
             fig_cuisine_combo.update_layout(
                   xaxis_title="Cuisine",
                   yaxis_title="Order Count",
                   yaxis2_title="Average Rating",
                   legend=dict(x=0.01, y=0.99),
                   title="Cuisine: Order Count vs Avg Rating"
               )
             st.plotly_chart(fig_cuisine_combo, use_container_width=True,width=400, height=250)
            
             st.markdown("---")
        
   #ROW 3: Charts (Cuisine Sales, Payment Mode, Item Wise Sales)
   row3_col1, row3_col2, row3_col3 = st.columns(3, gap="small", vertical_alignment="top") 
        
   with row3_col1:
        with st.container(height=250, border=True, key="cs"):
             #st.subheader("Cuisine Sales")
             cuisine_sales = filtered_df.groupby('cuisine')['sales_amount'].sum().reset_index()
             fig_c_sales = px.bar(cuisine_sales, title="Cuisine Sales", x='cuisine', y='sales_amount', 
                                 labels={'sales_amount': 'Sales Amount'},
                                 color_discrete_sequence=["#5E5015"])
             st.plotly_chart(fig_c_sales, use_container_width=True,width=400, height=250)
            
   with row3_col2:
        with st.container(height=250, border=True, key="pm"):
             #st.subheader("Payment Mode Share")
             mode_sales = filtered_df.groupby('payment_mode')['sales_amount'].sum().reset_index()
             fig_mode = px.pie(mode_sales, title="Payment Mode Share", values='sales_amount', names='payment_mode', hole=0.5)
             st.plotly_chart(fig_mode, use_container_width=True,width=400, height=250)
                
   with row3_col3:
        with st.container(height=250, border=True, key="is"):
             #st.subheader("Top Item Wise Sales")
             item_sales = filtered_df.groupby('Item_name')['sales_amount'].sum().reset_index()
             # Sort and pick top 10 items to prevent the chart from cluttering if list is huge
             item_sales = item_sales.sort_values(by='sales_amount', ascending=False).head(10)
             fig_item = px.bar(item_sales,  title="Top Item Wise Sales", x='sales_amount', y='Item_name', orientation='h',
                              labels={'sales_amount': 'Sales Amount', 'Item_name': 'Item'},
                              color_discrete_sequence=["#663f0c"])
             fig_item.update_layout(yaxis={'categoryorder':'total ascending'})
             st.plotly_chart(fig_item, use_container_width=True,width=400, height=250)
