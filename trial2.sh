#!/bin/bash
name="John"
echo "Hello $name"
b="hello $name"
read -p "Press enter to continue "
# Now trial1.sh can use the $name variablebash

printf '%s\n' "$b"
read -p "Enter your name: " your_name
my_variable="Hello World"

echo $my_variable
printf '%s\n' "$my_variable"
exit