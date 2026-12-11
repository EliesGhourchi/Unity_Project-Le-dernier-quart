using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
public class HandInputListener: MonoBehaviour
{
    [SerializeField] private InputActionProperty gripAction;
    [SerializeField] private Animator handAnimator;

    // Update is called once per frame
    private void Update()
    {
        float gripValue = gripAction.action.ReadValue<float>();
        handAnimator.SetFloat(name:"Grip", gripValue);
    }
}
    