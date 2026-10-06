from my_package.Frontend import BMICalculator  # type:ignore


def testBMICalculatorFail():
    # this will fail not correct bmi correct bmi that will pass is 25.82 while 100.0 will fail
    result = BMICalculator.calculateBMI(70, 180)
    assert result != 100.0


def testBMICalculatorPass():
    result = BMICalculator.calculateBMI(70, 180)
    assert result == 25.82


def testBMICalculatorInvalid():
    assert BMICalculator.calculateBMI(0, 180) is None
    assert BMICalculator.calculateBMI(70, -5) is None


def testBMICategory():
    assert BMICalculator.bmiCategory(17)[0] == "Underweight"
    assert BMICalculator.bmiCategory(22)[0] == "Healthy weight"
    assert BMICalculator.bmiCategory(25.82)[0] == "Overweight"
    assert BMICalculator.bmiCategory(31)[0] == "Obese"
