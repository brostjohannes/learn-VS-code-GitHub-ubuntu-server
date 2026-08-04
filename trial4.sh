#!/bin/bash
name="John"
echo "Hello $name"
b="hello $name"
read -p "Press enter to continue "
# Now trial1.sh can use the $name variablebash

printf "$b" 
read -p
my_variable="Hello World"
echo $my_variable
printf '%s\n' "That is $my_variable"
read -p "Press enter to continue "
exit