# create virtualenv
```
mkdir -pv joelswebapp/
cd joelswebapp/
python3 -m venv .venv/
```

# install flask
```
# inside joelswebapp folder
pip install Flask

# to see the installed packages in the venv
pip freeze > requirements.txt
cat requirements.txt

```

# write code
# running the app
```
flask run --port <port_number> # can be anything like 8888
```



# todo app functionality

CRUD - GET, POST, PUT and DELETE

## functionality

1. adding a todo
2. updating the todo
3. listing all todos
4. deleting the todo

save everything in json file format