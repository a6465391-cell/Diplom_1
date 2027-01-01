import pytest
from unittest.mock import Mock

from praktikum.burger import Burger
from praktikum.bun import Bun
from praktikum.ingredient import Ingredient

@pytest.fixture
def burger():
    return Burger()

@pytest.fixture
def mock_bun():
    bun = Mock(spec=Bun)
    bun.get_name.return_value = 'black bun'
    bun.get_price.return_value = 100.0
    return bun

def make_mock_ingredient(ingredient_type, name, price):
    ingredient = Mock(spec=Ingredient)
    ingredient.get_type.return_value = ingredient_type
    ingredient.get_name.return_value = name
    ingredient.get_price.return_value = price
    return ingredient

def test_set_buns_assigns_bun(burger, mock_bun):
    burger.set_buns(mock_bun)
    assert burger.bun is mock_bun

def test_set_buns_overwrites_previous_bun(burger, mock_bun):
    burger.set_buns(Mock(spec=Bun))
    burger.set_buns(mock_bun)
    assert burger.bun is mock_bun

def test_add_ingredient_appends(burger):
    ingredient = make_mock_ingredient('FILLING', 'cutlet', 50.0)
    burger.add_ingredient(ingredient)
    assert burger.ingredients == [ingredient]

def test_add_ingredient_keeps_order(burger):
    sauce = make_mock_ingredient('SAUCE', 'sour cream', 30.0)
    filling = make_mock_ingredient('FILLING', 'cutlet', 100.0)
    burger.add_ingredient(sauce)
    burger.add_ingredient(filling)
    assert burger.ingredients == [sauce, filling]

@pytest.mark.parametrize('index, expected_left', [
    (0, ['second', 'third']), 
    (1, ['first', 'third']),  
    (2, ['first', 'second']), 
])
def test_remove_ingredient_removes_by_index(burger, index, expected_left):
    ingredients = [
        make_mock_ingredient('SAUCE', 'first', 10.0),
        make_mock_ingredient('SAUCE', 'second', 20.0),
        make_mock_ingredient('FILLING', 'third', 30.0),
    ]
    for ingredient in ingredients:
        burger.add_ingredient(ingredient)
    burger.remove_ingredient(index)
    left_names = [item.get_name() for item in burger.ingredients]
    assert left_names == expected_left

def test_remove_ingredient_raises_on_wrong_index(burger):
    with pytest.raises(IndexError):
        burger.remove_ingredient(0)

@pytest.mark.parametrize('index, new_index, expected_names', [
    (2, 0, ['third', 'first', 'second']),   
    (0, 2, ['second', 'third', 'first']),   
    (1, 1, ['first', 'second', 'third']),   
    (0, 3, ['second', 'third', 'first']),   
])
def test_move_ingredient_repositions(burger, index, new_index, expected_names):
    for name in ['first', 'second', 'third']:
        burger.add_ingredient(make_mock_ingredient('FILLING', name, 10.0))

    burger.move_ingredient(index, new_index)

    assert [item.get_name() for item in burger.ingredients] == expected_names

@pytest.mark.parametrize('use_sauce, use_filling, expected_price', [
    (False, False, 200.0),  
    (True,  False, 230.0),   
    (False, True,  300.0),  
    (True,  True,  330.0),   
])
def test_get_price_sums_bun_twice_and_ingredients(burger, mock_bun, use_sauce, use_filling, expected_price):
    burger.set_buns(mock_bun)
    if use_sauce:
        burger.add_ingredient(make_mock_ingredient('SAUCE', 'sour cream', 30.0))
    if use_filling:
        burger.add_ingredient(make_mock_ingredient('FILLING', 'cutlet', 100.0))
    assert burger.get_price() == expected_price

def test_get_price_counts_bun_twice(burger, mock_bun):
    burger.set_buns(mock_bun)
    assert burger.get_price() == mock_bun.get_price.return_value * 2

def test_get_price_without_bun_raises_attribute_error():
    burger = Burger()
    with pytest.raises(AttributeError):
        burger.get_price()

BUN_LINE = '(==== {name} ====)'

def bun_lines(mock_bun):
    return BUN_LINE.format(name=mock_bun.get_name())

@pytest.mark.parametrize('ingredient_type, type_in_receipt', [
    ('SAUCE', 'sauce'),
    ('FILLING', 'filling'),
])
def test_get_receipt_ingredient_types(burger, mock_bun, ingredient_type, type_in_receipt):
    burger.set_buns(mock_bun)
    burger.add_ingredient(make_mock_ingredient(ingredient_type, 'cheese', 50.0))
    lines = burger.get_receipt().splitlines()
    assert len(lines) == 5                       
    assert lines[0] == bun_lines(mock_bun)       
    assert lines[1] == f'= {type_in_receipt} cheese ='
    assert lines[2] == bun_lines(mock_bun)       
    assert lines[3] == ''                       
    assert lines[4] == f'Price: {burger.get_price()}'


def test_get_receipt_empty_ingredients(burger, mock_bun):
    burger.set_buns(mock_bun)
    lines = burger.get_receipt().splitlines()
    price_line = lines[-1]
    assert len(lines) == 4                       
    assert lines[0] == bun_lines(mock_bun)       
    assert lines[1] == bun_lines(mock_bun)       
    assert lines[2] == ''                        
    assert price_line.startswith('Price: ')
    assert float(price_line.replace('Price: ', '')) == burger.get_price()

def test_get_receipt_keeps_ingredient_order(burger, mock_bun):
    burger.set_buns(mock_bun)
    burger.add_ingredient(make_mock_ingredient('SAUCE', 'chili sauce', 30.0))
    burger.add_ingredient(make_mock_ingredient('FILLING', 'cutlet', 100.0))
    burger.add_ingredient(make_mock_ingredient('FILLING', 'cheese', 50.0))
    lines = burger.get_receipt().splitlines()

    assert lines[0] == bun_lines(mock_bun)           
    assert lines[1] == '= sauce chili sauce ='
    assert lines[2] == '= filling cutlet ='
    assert lines[3] == '= filling cheese ='
    assert lines[4] == bun_lines(mock_bun)           
    assert lines[-1] == f'Price: {burger.get_price()}'

def test_get_receipt_integration_real_objects():
    burger = Burger()
    burger.set_buns(Bun('red bun', 100.0))
    burger.add_ingredient(Ingredient('SAUCE', 'sour cream', 50.0))
    lines = burger.get_receipt().splitlines()
    assert lines[0] == '(==== red bun ====)'         
    assert lines[1] == '= sauce sour cream ='         
    assert lines[2] == '(==== red bun ====)'          
    assert lines[3] == ''                             
    assert lines[4] == f'Price: {burger.get_price()}' 
