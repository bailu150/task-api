from task_api.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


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

# 测试正常签发并解析
def test_create_and_decode_jwt_token():
    token = create_access_token(1)
    response = decode_access_token(token)
    assert response == 1, "正常签发并解析测试时解析值错误"

# 测试传入错误的 token
def test_error_token():
    token = "test"
    response = decode_access_token(token)
    assert response is None, "错误的 token 通过了测试"

# 测试传入过期的 token
def test_expired_token():
    token = create_access_token(1,-1)
    response = decode_access_token(token)
    assert response is None, "过期的 token 通过了测试"