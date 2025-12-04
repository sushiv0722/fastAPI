from fastapi import FastAPI

app=FastAPI()

@app.get("/")
def hello():
    return {"message":"hello shivam bhaai"}

@app.get("/about")
def about():
    return {"message":"this is about page","name":"shivam mishra","age":20,"institute":"NITK SURATHKAL","doc_type":"Dictionary"}

