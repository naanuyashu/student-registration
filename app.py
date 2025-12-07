from flask import Flask, render_template, request, redirect, url_for
app = Flask(__name__)

# simple in-memory "DB" for demo
students = []

@app.route('/', methods=['GET','POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        if name:
            students.append(name)
        return redirect(url_for('index'))
    return render_template('index.html', students=students)

@app.route('/delete/<int:idx>', methods=['POST'])
def delete(idx):
    if 0 <= idx < len(students):
        students.pop(idx)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
