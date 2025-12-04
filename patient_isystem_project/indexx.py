from fastapi import FastAPI , HTTPException, Path , Query 
from fastapi.responses import JSONResponse
import json
from pydantic import BaseModel,Field,computed_field 
from typing import Annotated ,Literal,Optional

app=FastAPI()

@app.get("/")
def home():
    return {"message":"welcome to homepage"}

@app.get("/about")
def about():
    return {"message":"this is an Patient management system"}

# method to load the data 

def load_data():
    with open('patient.json','r') as file:
        data=json.load(file)
    return data
## method to save data into the patient.json file 

def save_data(data):
    with open('patient.json','w') as f:
        json.dump(data,f)

# pydantic structure to validate the data inserted by the user 

class patient(BaseModel):
    id:Annotated[str,Field(...,description='enter valid patient id')]
    name:Annotated[str,Field(...,description='enter name of patient')]
    city:Annotated[str,Field(...,description='enter city where patient leaves')]
    age:Annotated[int,Field(...,description='enter age of the patient',gt=0)]
    gender:Annotated[Literal['male','female','other'],Field(...,description='enter patient gender')]
    height:Annotated[float,Field(...,description='enter height of the patient in meter')]
    weight:Annotated[float,Field(...,description='enter weight of the patient in meter')]
    @computed_field
    @property
    def bmi(self)->float:
        bmi=round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return 'underweight'
        elif self.bmi<25:
            return 'Normal'
        elif self.bmi<30:
            return 'over weight'
        else:
            return 'Obese'
#pydantic structure or object to validate the updated patiebnt info 

class updatedPatient(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None,gt=0)]
    gender:Annotated[Optional[Literal['male','female','other']],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None)]
    weight:Annotated[Optional[float],Field(default=None)]





# endpoint to see all the patien records 

@app.get("/view")
def view_data():
    data=load_data()
    return data


# endpoint to get record of perticular patient 

@app.get("/patient/{patient_id}")
def get_patient(patient_id:str=Path(...,description='you need to enter valid user id of DB',example=' for example put P001')):
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=400,detail='user id does not exist in the DB')

# endpoint to get the sorted data if user wish to 

@app.get("/sort")
def sort_data(sort_by:str=Query(...,description='sort the data based on height ,weight, and bmi')
              ,order:str=Query(...,description='select the order aasc or desc')):
    valid_field=['weight','height','bmi']
    # validating aorrect parameter
    if sort_by not in valid_field:
        raise HTTPException(status_code=400,detail=f'the feild {sort_by} is not a valid select valid one')
    # validating second parameter
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='order is not valid , select either asc or desc only')
    # checking asc or desc is selected by the user based on that will sort the data 
    sort_order= True if order=='desc' else False
    #loading the data 
    data=load_data()
    # getting sorted order of the data 
    sorted_data=sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sort_order)

    return sorted_data


# inserting an record into the json file 

@app.post("/create")
def creat_patient(patient:patient):
    # load data to check
    data=load_data()
    # validating the patient
    if patient.id in data:
        raise HTTPException(status_code=400,detail='patient already exist')
    # insert new patient
    data[patient.id]=patient.model_dump(exclude=['id'])

    # update the final list
    save_data(data)

    # creating an http response for the success 
    return JSONResponse(status_code=201,content={'message':'patient record created successfully in the DB'})


# endpoint for the update :

@app.put("/update/{patient_id}")
def update_patient(patient_id:str,updated_patient:updatedPatient):

    # load data 
    data=load_data()

    # validating that id exist or not 

    if patient_id not in data:
        raise HTTPException(status_code=400,detail='invalid patient id')
    
    existing_patient_info=data[patient_id]

    updated_patient_info=updated_patient.model_dump(exclude_unset=True)

    for key, value in updated_patient_info.items():
        existing_patient_info[key]=value

    ## we need to updated value of bmi and verdict that is new verdict based on updated fields thats why creating an obj of patient class again
    existing_patient_info['id']=patient_id
    pydantic_patient_info=patient(**existing_patient_info)

    new_updated_patient_dic=pydantic_patient_info.model_dump(exclude=['id'])

    data[patient_id]=new_updated_patient_dic

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'patient info updated successfully '})


# end point to delete the record of the patient 

@app.delete("/delete/{patient_id}")
def delete(patient_id:str):
    data=load_data()
    # validating the id 
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='patient not found')
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'deleted successfuully'})

    


    




