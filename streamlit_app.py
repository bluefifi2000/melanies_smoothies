import streamlit as st
import traceback
import os
import pandas as pd
from snowflake.snowpark.functions import col

try:
    cnx = st.connection("snowflake")
    session = cnx.session()
    st.success("✅ Connected successfully!")
    
except Exception as e:
    st.error(f"❌ Connection Error: {str(e)}")
    st.code(traceback.format_exc())  # Shows full error trace
  


# Import python packages
# import streamlit as st
# import os
# from snowflake.snowpark.functions import col

# Write directly to the app
st.title(":cup_with_straw: Customize Smoothie!:cup_with_straw:")
st.write(
  """Choose your fruits you want in your custom Smoothie!
  """
)

# Add Order Name Box

name_on_order = st.text_input("Name on Smoothie: ")
st.write("The name on your Smoothie is", name_on_order)

# Comments to be removed after testing
cnx = st.connection("snowflake")
session = cnx.session()


# need to seach via the new created column search on, we use Panda (to be imported)
my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'), col('SEARCH_ON'))
# st.dataframe(data=my_dataframe, use_container_width=True)

# my_dataframe = session.table("smoothies.public.fruit_options").select(col('fruit_name'))
# st.dataframe(data=my_dataframe, use_container_width=True)

# Convert the Snowpark Dataframe to a Pandas Dataframe so we can use the LOC function
pd_df = my_dataframe.to_pandas()
st.dataframe(pd_df)
#  to stopper temporary the app this step
# st.stop()

# Create multiselect with limited selection
ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    # my_dataframe,  # List of options / not more available once convert to panda
    pd_df['FRUIT_NAME'].tolist(),  # Convert to list
    max_selections=5  # Limit to 5 selections
)

# New section to display smoothiefroot nutrition information, to know the nutrition info for the chosen fruits, 2 lines coding are moved to the ingrediens_list session
import requests
# smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")
# st.text(smoothiefroot_response.json())
# sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)

# Display the selected ingredients convert LIST to String to be inserted into Snow Order table for ingrediant
if ingredients_list:
   #  st.write("Selected ingredients:", ingredients_list)
   #  st.text(f"Selected: {ingredients_list}")
    ingredients_string=''
    for fruit_chosen in ingredients_list:
        ingredients_string+=fruit_chosen+' '
        # via the fruit name , use search on column for the search name by API of nutrition info
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        st.subheader(fruit_chosen + ' Nutrition Information')
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/" + search_on)
     #  smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)
        
    # st.write(ingredients_string)
    # Insert the ingredients info and Order into SNOW Table
    my_insert_stmt = """ insert into smoothies.public.orders(ingredients,NAME_ON_ORDER)
                    values ('""" + ingredients_string + """','""" + name_on_order + """')"""

    # st.write(my_insert_stmt)
    time_to_insert =st.button ('Submit Order')

    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success(f"Your Smoothie is ordered, {name_on_order}!", icon="✅")
