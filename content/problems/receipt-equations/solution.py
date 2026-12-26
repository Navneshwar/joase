def receipt_equations(digits, target):
    result = []
    def extend(i,expression,value,last):
        if i == len(digits):
            if value == target:
                result.append(expression)
            return
        for end in range(i+1,len(digits)+1):
            if end > i+1 and digits[i] == '0':
                break
            token = digits[i:end]
            number = int(token)
            if i == 0:
                extend(end,token,number,number)
            else:
                extend(end,expression+'+'+token,value+number,number)
                extend(end,expression+'-'+token,value-number,-number)
                # Replace the last signed term by its product.
                extend(end,expression+'*'+token,value-last+last*number,last*number)
    extend(0,'',0,0)
    return result
