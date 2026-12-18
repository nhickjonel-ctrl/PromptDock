problem="A college instructor wants to automate the computation of students' final grades. Each student has a quiz grade, laboratory grade, midterm grade, and final examination grade."
if __name__=='__main__':
 import solver
 try:print(solver.solve(dict(prompt=problem))[:300],solver.loaded)
 finally:solver.stop_model()
