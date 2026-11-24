from task_api.security import hash_password, verify_password

# 测试哈希结果不等于原密码
def test_hash_differs_from_plain():
    res_hash_password = hash_password("test_password")
    assert res_hash_password != "test_password", "测试哈希结果不等于原密码时失败"

# 测试正确的密码能通过校验
def test_verify_correct_password():
    res_hash_password = hash_password("test_password")
    res_correct_password = verify_password("test_password", res_hash_password)
    assert res_correct_password, "正确的密码没能通过校验"

# 测试错误的密码不能通过校验
def test_verify_incorrect_password():
    res_hash_password = hash_password("test_password")
    res_incorrect_password = verify_password("test_false_password", res_hash_password)
    assert not res_incorrect_password, "错误的密码通过了校验"

# 测试同一个密码哈希两次结果不同
def test_password_hash_again():
    res_hash_password = hash_password("test_password")
    res_hash_password_again = hash_password("test_password")
    assert res_hash_password_again != res_hash_password, "同一个密码哈希两次测试失败"