class Modelfile:
    _INSTRUCTIONS = ('FROM', 'PARAMETER', 'TEMPLATE', 'SYSTEM', 'ADAPTER', 'LICENCE', 'MESSAGE')
    _modelfile: str = f"" 

    def __init__(self, model) -> None:
        self.model = model
        self._modelfile = f"FROM {model}\n"
        
    def add_instruction(self, instruction, param, data):
        if instruction in self._INSTRUCTIONS:
            self._modelfile += f"{instruction} {param} {data}\n"
        else:
            raise KeyError(f"there's no such instruction as {instruction}")
        