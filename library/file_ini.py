#!/usr/bin/python

# Copyright: (c) 2026, Bence Haris <bnc_hrs@proton.me>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

DOCUMENTATION = r'''

    SOME DOCS WILL COME HERE
'''

EXAMPLES = r'''

    SAME WITH EXAMPLES
'''

RETURN = r'''

    AND FINALLY WITH RETURN
'''


from ansible.module_utils.basic import AnsibleModule
import configparser
import re

def write_to_ini(path, parser, section, option, value, state):
    if state == 'present':
        parser[section][option] = value
    with open(path, 'w') as configfile:
        parser.write(configfile)

def main():
    module = AnsibleModule(
        argument_spec=dict(
            path=dict(type='str', required=True),
            section=dict(type='str', required=False),
            option=dict(type='str', required=False),
            value=dict(type='str', required=False),
            state=dict(type='str', required=False),
            separator=dict(type='str', required=False, default=''),
        ),
        supports_check_mode=True,
    )

    path = module.params['path']
    section = module.params['section']
    option = module.params['option']
    new_value = module.params['value']
    state = module.params['state']
    separator = module.params['separator']
    result = dict(
            path = '/tmp/test.ini',
            changed = False,
            separator = separator,
            msg = '',
    )



    parser = configparser.ConfigParser(strict=False)
    try:
        parser.read(path)
    except Exception as e:
        module.fail_json(msg=f"Failed to parse {path}: {e}")

    if len(parser.read(path)) == 0 and state != 'present':
        module.fail_json(msg=f"File {path} does not exist")

    # Check if section present
    if not parser.has_section(section):
        if state == 'present':
            parser.add_section(section=section)
            write_to_ini(path, parser, section, option, new_value, state)
            
            # Handle Ansible Output
            result['value'] = new_value
            result['changed'] = True
            result['separator'] = separator
            module.exit_json(**result, found=True)
        elif state == "absent" and option is None:
            module.exit_json(**result, found=True)
        else:
            module.fail_json(msg=f"Section [{section}] not found in {path}")
    else:
        if state == 'absent' and option is None:
            parser.remove_section(section=section)
            write_to_ini(path, parser, section, option, new_value, state)      
            result['value'] = ""
            result['changed'] = True
            result['separator'] = ""
            result['msg'] = f"Section {section} removed from {path}"
            module.exit_json(**result, found=True)  

    # Check if option present
    if not parser.has_option(section, option):
        if state == 'present':
            write_to_ini(path, parser, section, option, new_value, state)
            result['value'] = new_value
            result['changed'] = True
            result['separator'] = separator
            module.exit_json(**result, found=True)
        else:
            module.fail_json(msg=f"Option {option} not found under [{section}]")      
    else:
        if state == 'absent' and new_value is None:
            parser.remove_option(section=section, option=option)
            write_to_ini(path, parser, section, option, new_value, state)
            result['value'] = ""
            result['changed'] = True
            result['separator'] = ""
            result['msg'] = f"Option {option} removed from {path}"
            module.exit_json(**result, found=True)  
        else:
            value = parser.get(section, option)
        
            
    # Handle value
    pattern = f"{new_value}(\{separator}|$)"
    if new_value != None and not re.search(pattern,value) and state == "present":
        write_value = f"{value}{separator}{new_value}"
        parser[section][option] = write_value
        with open(path, 'w') as configfile:
            parser.write(configfile)
            result['value'] = write_value.strip(separator)
            result['changed'] = True
            result['separator'] = separator
            result['msg'] = f"Value {write_value} successfully written to [{section}]:{option}"
    # TODO
    # Implement absent
    elif new_value != None and re.search(pattern, value) and state == 'absent':
        write_value = (re.sub(pattern, "",value)).strip(separator)
        parser[section][option] = write_value
        with open(path, 'w') as configfile:
            parser.write(configfile)
            result['value'] = write_value
            result['changed'] = True
            result['separator'] = separator
            result['msg'] = f"Value {new_value} successfully removed from [{section}]:{option}"

    else:
        result['value'] = value
        result['msg'] = "Value successfully returned"
    module.exit_json(**result, found=True)

if __name__ == '__main__':
    main()
