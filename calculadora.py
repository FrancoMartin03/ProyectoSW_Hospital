from validador_numero import operador_es_invalido
from suma import sumar
from resta import restar
from multiplicacion import multiplicar
from division import dividir

print("Iniciando calculadora...")

print("Por favor, ingrese la operacion")

print("1. Suma: +")
print("2. Resta: -")
print("3. Multiplicacion: *")
print("4. Division: /")

operador = input("Ingrese la operacion: ")
operando1 = input("Ingrese el primer operando:")
operando2 = input("Ingrese el segundo operando:")

if operador_es_invalido(operando1) or operador_es_invalido(operando2):
    print("Error: Uno de los operandos no es un numero valido")
    exit(1) 

print("El operador es: "+ operador)
print("El primer operando es: "+ operando1)
print("El segundo operando es: "+ operando2)

operando1 = int(operando1)
operando2 = int(operando2)

if operador == "+":
    print("Estoy sumando")
    #Crear archivo para crear la rama y la función que realice la suma, importarla e invocarla acá
    resultado = sumar(operando1, operando2)
    print("El resultado de la suma es: " + str(resultado))
elif operador == "-":
    print("Estoy restando")
    #Crear archivo para crear la rama y la función que realice la resta, importarla e invocarla acá
    resultado = restar(operando1, operando2)
    print("El resultado de la resta es: " + str(resultado))
elif operador == "*":
    print("Estoy multiplicando")
    #Crear archivo para crear la rama y la función que realice la multiplicación, importarla e invocarla acá
    resultado = multiplicar(operando1, operando2)
    print ("El resultado de la multiplicación es: " + str(resultado))
elif operador == "/":
    print("Estoy dividiendo")
    #Crear archivo para crear la rama y la función que realice la división, importarla e invocarla acá
    resultado = dividir(operando1, operando2)
    print ("El resultado de la división es: " + str(resultado))
else:
    print("Operador desconocido")